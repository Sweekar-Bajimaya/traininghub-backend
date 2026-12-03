from datetime import UTC, date, datetime, time

from django.test import TestCase
from django.utils import timezone

from apps.analytics import selectors
from apps.analytics.constants import ReportPeriod, TrendInterval
from apps.enquiries import services as enquiry_services
from apps.enquiries.constants import EnquiryStatus
from apps.enquiries.models import Enquiry
from apps.enquiries.tests.helpers import (
    approved_institute,
    count_queries,
    make_category,
    make_enquiry,
    make_training,
)

TODAY = date(2026, 12, 2)


def noon(day):
    return timezone.make_aware(datetime.combine(day, time(12)))


class ReportSelectorTests(TestCase):
    def setUp(self):
        self.institute, _, _ = approved_institute()
        self.training = make_training(self.institute, category=make_category())

    def enquiry_on(self, when, **overrides):
        enquiry = make_enquiry(self.training, **overrides)
        # created_at is auto_now_add, so move it afterwards; update() skips the auto field
        Enquiry.objects.filter(pk=enquiry.pk).update(created_at=when)
        return enquiry

    def test_the_trend_sums_to_its_total_and_has_the_right_number_of_points(self):
        self.enquiry_on(noon(date(2026, 11, 28)))
        expected_points = {
            (ReportPeriod.LAST_7_DAYS, TrendInterval.DAY): 7,
            (ReportPeriod.LAST_MONTH, TrendInterval.DAY): 30,
            (ReportPeriod.THIS_MONTH, TrendInterval.DAY): 2,
            (ReportPeriod.LAST_90_DAYS, TrendInterval.WEEK): 13,
            (ReportPeriod.LAST_90_DAYS, TrendInterval.DAY): 90,
        }
        # the enquiry (28 Nov) is inside every window except this-month (1 to 2 Dec)
        in_window = {ReportPeriod.THIS_MONTH: 0}
        for (period, interval), points in expected_points.items():
            with self.subTest(period=period, interval=interval):
                trend = selectors.enquiry_trend(
                    Enquiry.objects.all(), period, interval, TODAY
                )
                self.assertEqual(len(trend["series"]), points)
                # the real count, not the series' own sum
                self.assertEqual(trend["total"], in_window.get(period, 1))

    def test_the_enquiry_lands_in_its_own_day_and_week(self):
        self.enquiry_on(noon(date(2026, 11, 28)))
        qs = Enquiry.objects.all()
        daily = selectors.enquiry_trend(
            qs, ReportPeriod.LAST_7_DAYS, TrendInterval.DAY, TODAY
        )
        self.assertEqual(
            {b["start"]: b["count"] for b in daily["series"] if b["count"]},
            {date(2026, 11, 28): 1},
        )
        weekly = selectors.enquiry_trend(
            qs, ReportPeriod.LAST_90_DAYS, TrendInterval.WEEK, TODAY
        )
        # 28 Nov is in the newest bucket, 26 Nov to 2 Dec
        self.assertEqual(
            {b["start"]: b["count"] for b in weekly["series"] if b["count"]},
            {date(2026, 11, 26): 1},
        )
        self.assertEqual((weekly["peak"], weekly["current"]), (1, 1))

    def test_the_two_weeks_of_the_summary(self):
        self.enquiry_on(noon(date(2026, 11, 28)))  # this week: 26 Nov to 2 Dec
        self.enquiry_on(noon(date(2026, 11, 20)))  # last week: 19 to 25 Nov
        self.enquiry_on(noon(date(2026, 11, 20)))
        summary = selectors.admin_summary(Enquiry.objects.all(), TODAY)
        # plain dates (a datetime would not equal them), and the contract's key names
        self.assertEqual(
            summary["this_week"],
            {"count": 1, "start": date(2026, 11, 26), "end": date(2026, 12, 2)},
        )
        self.assertEqual(
            summary["last_week"],
            {"count": 2, "start": date(2026, 11, 19), "end": date(2026, 11, 25)},
        )
        self.assertEqual(summary["change_percent"], -50.0)
        self.assertEqual(summary["trainings_with_enquiries"], 1)

    def test_the_month_ends_at_local_midnight(self):
        # 23:59 on 30 Nov (Nepal) is last month; 18:30 UTC on 30 Nov is 00:15 on 1 Dec, so this month
        self.enquiry_on(timezone.make_aware(datetime(2026, 11, 30, 23, 59)))
        self.enquiry_on(datetime(2026, 11, 30, 18, 30, tzinfo=UTC))
        last = selectors.enquiry_trend(
            Enquiry.objects.all(), ReportPeriod.LAST_MONTH, today=TODAY
        )
        this = selectors.enquiry_trend(
            Enquiry.objects.all(), ReportPeriod.THIS_MONTH, today=TODAY
        )
        self.assertEqual((last["total"], this["total"]), (1, 1))

    def test_the_summary_total_is_the_dashboards_total(self):
        make_enquiry(self.training)
        make_enquiry(self.training, status=EnquiryStatus.CONVERTED)
        summary = selectors.admin_summary(Enquiry.objects.all(), TODAY)
        dashboard = enquiry_services.admin_counts(Enquiry.objects.all())
        self.assertEqual(summary["total"], dashboard["total"])
        self.assertEqual(summary["converted"], dashboard["converted"])
        self.assertEqual(summary["conversion_rate"], 50.0)

    def test_the_status_split_sums_to_the_total(self):
        make_enquiry(self.training)
        make_enquiry(self.training, status=EnquiryStatus.CONTACTED)
        result = selectors.portal_summary(Enquiry.objects.all(), self.institute.pk)
        self.assertEqual(
            sum(row["count"] for row in result["by_status"]), result["total"]
        )

    def test_a_breakdown_with_room_for_every_group_sums_to_the_total(self):
        make_enquiry(self.training)
        result = selectors.breakdown(Enquiry.objects.all(), "category", limit=50)
        self.assertEqual(
            sum(row["count"] for row in result["results"]), result["total"]
        )

    def test_queries(self):
        qs = Enquiry.objects.all()
        self.assertEqual(count_queries(lambda: selectors.admin_summary(qs, TODAY)), 1)
        self.assertEqual(
            count_queries(lambda: selectors.enquiry_trend(qs, today=TODAY)), 1
        )
        self.assertEqual(
            count_queries(lambda: selectors.breakdown(qs, "institute", 8)), 2
        )
        self.assertEqual(
            count_queries(lambda: list(selectors.institute_conversion(qs))), 1
        )
