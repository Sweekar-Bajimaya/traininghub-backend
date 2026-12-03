from datetime import date

from django.test import SimpleTestCase

from apps.analytics import services
from apps.analytics.constants import ReportPeriod, TrendInterval


class PeriodRangeTests(SimpleTestCase):
    def test_every_preset_on_a_wednesday(self):
        today = date(2026, 12, 2)
        expected = {
            ReportPeriod.LAST_7_DAYS: (date(2026, 11, 26), today),
            ReportPeriod.THIS_MONTH: (date(2026, 12, 1), today),
            ReportPeriod.LAST_MONTH: (date(2026, 11, 1), date(2026, 11, 30)),
            ReportPeriod.LAST_90_DAYS: (date(2026, 9, 4), today),
        }
        for period, days in expected.items():
            with self.subTest(period):
                self.assertEqual(services.period_range(period, today), days)

    def test_last_month_in_january_is_december_of_the_year_before(self):
        self.assertEqual(
            services.period_range(ReportPeriod.LAST_MONTH, date(2027, 1, 15)),
            (date(2026, 12, 1), date(2026, 12, 31)),
        )

    def test_last_month_after_a_leap_february(self):
        self.assertEqual(
            services.period_range(ReportPeriod.LAST_MONTH, date(2028, 3, 31)),
            (date(2028, 2, 1), date(2028, 2, 29)),
        )

    def test_this_month_on_the_first_is_one_day(self):
        today = date(2026, 12, 1)
        self.assertEqual(
            services.period_range(ReportPeriod.THIS_MONTH, today), (today, today)
        )

    def test_ninety_days_across_a_year_change(self):
        first, last = services.period_range(
            ReportPeriod.LAST_90_DAYS, date(2027, 1, 10)
        )
        self.assertEqual((first, last), (date(2026, 10, 13), date(2027, 1, 10)))


class BucketTests(SimpleTestCase):
    def test_ninety_days_by_week_is_13_buckets_and_only_the_oldest_is_short(self):
        first, last = services.period_range(
            ReportPeriod.LAST_90_DAYS, date(2026, 12, 2)
        )
        found = services.buckets(first, last, TrendInterval.WEEK)
        self.assertEqual(len(found), 13)
        self.assertEqual(
            found[0], (date(2026, 9, 4), date(2026, 9, 9))
        )  # 6 days: partial
        self.assertEqual(found[1], (date(2026, 9, 10), date(2026, 9, 16)))
        self.assertEqual(found[-1], (date(2026, 11, 26), date(2026, 12, 2)))

    def test_daily_buckets_cover_every_day_once(self):
        first, last = services.period_range(ReportPeriod.LAST_MONTH, date(2026, 12, 2))
        self.assertEqual(len(services.buckets(first, last, TrendInterval.DAY)), 30)

    def test_the_week_windows_are_the_last_7_days_and_the_7_before(self):
        this, last = services.week_windows(date(2026, 12, 2))
        self.assertEqual(this, (date(2026, 11, 26), date(2026, 12, 2)))
        self.assertEqual(last, (date(2026, 11, 19), date(2026, 11, 25)))


class DayBoundsTests(SimpleTestCase):
    def test_a_day_runs_from_local_midnight(self):
        start, end = services.day_bounds(date(2026, 12, 2), date(2026, 12, 2))
        self.assertEqual(start.isoformat(), "2026-12-02T00:00:00+05:45")
        self.assertEqual(end.isoformat(), "2026-12-03T00:00:00+05:45")


class PercentTests(SimpleTestCase):
    def test_rates(self):
        self.assertEqual(services.percent(30, 174), 17.2)
        self.assertEqual(services.percent(0, 10), 0.0)
        self.assertIsNone(services.percent(0, 0))

    def test_change(self):
        self.assertEqual(services.change_percent(15, 10), 50.0)
        self.assertEqual(services.change_percent(5, 10), -50.0)
        self.assertIsNone(services.change_percent(5, 0))
