from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from apps.analytics import services
from apps.analytics.constants import ReportPeriod
from apps.analytics.tests.helpers import make_enquiry_days_ago
from apps.common.models.category import Category
from apps.enquiries.constants import EnquiryStatus
from apps.enquiries.tests.helpers import (
    PASSWORD,
    User,
    approved_institute,
    count_queries,
    make_admin,
    make_category,
    make_enquiry,
    make_training,
)

ROOT = "/api/v1/admin/"
REPORTS = ROOT + "reports/"
# every report route; the breakdown needs its required `by`
ROUTES = (
    REPORTS + "summary/",
    REPORTS + "trend/",
    REPORTS + "breakdown/?by=institute",
    REPORTS + "institutes/",
    REPORTS + "periods/",
)
S = EnquiryStatus


class AdminReportTestCase(APITestCase):
    def setUp(self):
        self.institute, self.owner, _ = approved_institute()
        self.other_institute, _, _ = approved_institute(
            "Beta Institute", "beta@example.com", code=2
        )
        self.training = make_training(
            self.institute, category=make_category(), title="Alpha course"
        )
        self.other_training = make_training(
            self.other_institute,
            category=make_category("Barista", "Hospitality"),
            title="Beta course",
        )
        self.reader = make_admin("reader@example.com", permissions=("manage_enquiries",))
        self.client.force_authenticate(self.reader)


class AccessTests(AdminReportTestCase):
    def test_access_matrix(self):
        no_permission = make_admin("trainings@example.com", permissions=("manage_trainings",))
        super_admin = User.objects.create_superuser("root@example.com", PASSWORD)
        # `manage_enquiries` or the Super Admin may read; an anonymous caller, an institute owner and
        # an admin without the permission may not
        for user, expected in (
            (None, 401),
            (self.owner, 403),
            (no_permission, 403),
            (self.reader, 200),
            (super_admin, 200),
        ):
            self.client.force_authenticate(user)
            for url in ROUTES:
                with self.subTest(user=getattr(user, "email", "anonymous"), url=url):
                    self.assertEqual(self.client.get(url).status_code, expected)

    def test_the_reports_are_read_only(self):
        for url in ROUTES:
            for method in ("post", "put", "patch", "delete"):
                with self.subTest(url=url, method=method):
                    res = getattr(self.client, method)(url, {}, format="json")
                    self.assertEqual(res.status_code, 405)


class SummaryTests(AdminReportTestCase):
    URL = REPORTS + "summary/"

    def test_an_empty_platform_reads_zero_and_null_rates(self):
        data = self.client.get(self.URL).data
        self.assertEqual(
            (data["total"], data["trainings_with_enquiries"], data["converted"]), (0, 0, 0)
        )
        self.assertIsNone(data["conversion_rate"])
        self.assertIsNone(data["change_percent"])
        self.assertEqual((data["this_week"]["count"], data["last_week"]["count"]), (0, 0))

    def test_the_cards(self):
        make_enquiry(self.training)
        make_enquiry(self.training, status=S.CONVERTED)
        make_enquiry_days_ago(self.training, 8)  # last week
        make_enquiry_days_ago(self.other_training, 30)  # older: in neither week
        data = self.client.get(self.URL).data
        today = timezone.localdate()
        self.assertEqual(data["total"], 4)  # all time
        self.assertEqual(data["trainings_with_enquiries"], 2)
        self.assertEqual((data["converted"], data["conversion_rate"]), (1, 25.0))
        # plain dates, not timestamps; the weeks are rolling: the last 7 days and the 7 before
        self.assertEqual(
            data["this_week"],
            {"count": 2, "start": str(today - timedelta(days=6)), "end": str(today)},
        )
        self.assertEqual(
            data["last_week"],
            {
                "count": 1,
                "start": str(today - timedelta(days=13)),
                "end": str(today - timedelta(days=7)),
            },
        )
        self.assertEqual(data["change_percent"], 100.0)

    def test_the_total_is_the_dashboards_total(self):
        make_enquiry(self.training)
        make_enquiry(self.other_training)
        make_enquiry_days_ago(self.training, 90)
        dashboard = self.client.get(ROOT + "dashboard/summary/").data["enquiries"]
        self.assertEqual(self.client.get(self.URL).data["total"], dashboard["total"])


class TrendTests(AdminReportTestCase):
    URL = REPORTS + "trend/"

    def test_the_default_is_last_month_by_day(self):
        data = self.client.get(self.URL).data
        first, last = services.period_range(ReportPeriod.LAST_MONTH)
        self.assertEqual(
            data["period"],
            {"value": "last-month", "label": "Last month", "start": str(first), "end": str(last)},
        )
        self.assertEqual(data["interval"], "day")
        self.assertEqual(len(data["series"]), (last - first).days + 1)
        self.assertEqual((data["total"], data["peak"], data["current"]), (0, 0, 0))

    def test_ninety_days_is_13_weeks_and_only_the_oldest_is_partial(self):
        data = self.client.get(self.URL, {"period": "last-90-days"}).data
        self.assertEqual(data["interval"], "week")
        self.assertEqual(len(data["series"]), 13)
        self.assertEqual([b["partial"] for b in data["series"]], [True] + [False] * 12)

    def test_the_interval_can_be_chosen(self):
        daily = self.client.get(self.URL, {"period": "last-90-days", "interval": "day"}).data
        self.assertEqual(len(daily["series"]), 90)
        self.assertFalse(any(b["partial"] for b in daily["series"]))
        weekly = self.client.get(self.URL, {"period": "last-7-days", "interval": "week"}).data
        self.assertEqual(len(weekly["series"]), 1)
        self.assertFalse(weekly["series"][0]["partial"])

    def test_it_counts_every_institutes_enquiries_inside_the_period(self):
        make_enquiry(self.training)
        make_enquiry(self.training)
        make_enquiry(self.other_training)
        make_enquiry_days_ago(self.training, 20)  # outside the last 7 days
        data = self.client.get(self.URL, {"period": "last-7-days"}).data
        self.assertEqual((data["total"], data["peak"], data["current"]), (3, 3, 3))
        self.assertEqual(sum(bucket["count"] for bucket in data["series"]), 3)
        self.assertEqual(data["series"][-1]["count"], 3)  # today is the newest point

    def test_this_month_includes_today(self):
        make_enquiry(self.training)
        data = self.client.get(self.URL, {"period": "this-month"}).data
        self.assertEqual(data["total"], 1)

    def test_bad_input_is_a_400(self):
        for params, field in (({"period": "nope"}, "period"), ({"interval": "month"}, "interval")):
            with self.subTest(params=params):
                res = self.client.get(self.URL, params)
                self.assertEqual(res.status_code, 400)
                self.assertIn(field, res.data)


class BreakdownTests(AdminReportTestCase):
    URL = REPORTS + "breakdown/"

    def rows(self, **params):
        data = self.client.get(self.URL, params).data
        return data, [(row["name"], row["count"]) for row in data["results"]]

    def test_by_institute_most_enquiries_first(self):
        for _ in range(3):
            make_enquiry(self.training)
        make_enquiry(self.other_training)
        data, rows = self.rows(by="institute")
        self.assertEqual((data["by"], data["total"]), ("institute", 4))
        self.assertEqual(rows, [("Alpha Institute", 3), ("Beta Institute", 1)])
        self.assertEqual(data["results"][0]["id"], self.institute.pk)

    def test_by_training(self):
        make_enquiry(self.training)
        make_enquiry(self.other_training)
        make_enquiry(self.other_training)
        _, rows = self.rows(by="training")
        self.assertEqual(rows, [("Beta course", 2), ("Alpha course", 1)])

    def test_a_category_rolls_up_to_its_top_level_parent(self):
        django = make_training(
            self.institute, category=make_category("Django", "Technology"), title="Django"
        )
        technology = Category.objects.get(name="Technology", parent=None)
        # a training may also sit directly in a top-level category
        talks = make_training(self.institute, category=technology, title="Tech talks")
        for training in (self.training, django, talks, self.other_training):
            make_enquiry(training)
        data, rows = self.rows(by="category")
        # Python, Django and the top-level training all count as Technology; Barista as Hospitality
        self.assertEqual(rows, [("Technology", 3), ("Hospitality", 1)])
        self.assertEqual(data["results"][0]["id"], technology.pk)

    def test_the_limit_cuts_the_list_but_not_the_total(self):
        make_enquiry(self.training)
        make_enquiry(self.other_training)
        data, rows = self.rows(by="institute", limit=1)
        self.assertEqual((len(rows), data["total"]), (1, 2))

    def test_the_default_limit_is_ten(self):
        for i in range(11):
            make_enquiry(make_training(self.institute, title=f"Course {i:02d}"))
        data, rows = self.rows(by="training")
        self.assertEqual((len(rows), data["total"]), (10, 11))

    def test_ties_are_ordered_by_name(self):
        make_enquiry(self.other_training)
        make_enquiry(self.training)
        _, rows = self.rows(by="institute")
        self.assertEqual([name for name, _ in rows], ["Alpha Institute", "Beta Institute"])

    def test_an_empty_platform(self):
        data, rows = self.rows(by="training")
        self.assertEqual((data["total"], rows), (0, []))

    def test_bad_input_is_a_400(self):
        for params in (
            {},  # `by` is required
            {"by": "location"},  # there is no location breakdown
            {"by": "institute", "limit": 0},
            {"by": "institute", "limit": 51},
            {"by": "institute", "limit": "many"},
        ):
            with self.subTest(params=params):
                self.assertEqual(self.client.get(self.URL, params).status_code, 400)


class InstituteTableTests(AdminReportTestCase):
    URL = REPORTS + "institutes/"

    def test_one_row_per_institute_with_enquiries(self):
        make_enquiry(self.training)  # NEW
        make_enquiry(self.training, status=S.CONTACTED)
        make_enquiry(self.training, status=S.CONVERTED)
        make_enquiry(self.training, status=S.CLOSED)
        make_enquiry(self.other_training)
        approved_institute("Gamma Institute", "gamma@example.com", code=3)  # no enquiries: no row
        data = self.client.get(self.URL).data
        self.assertEqual(data["count"], 2)
        first, second = data["results"]
        self.assertEqual(
            first["institute"],
            {"id": self.institute.pk, "slug": self.institute.slug, "name": "Alpha Institute"},
        )
        # `contacted` is "not NEW"
        self.assertEqual(
            (first["enquiries"], first["contacted"], first["converted"], first["conversion_rate"]),
            (4, 3, 1, 25.0),
        )
        self.assertEqual(
            (second["enquiries"], second["contacted"], second["converted"], second["conversion_rate"]),
            (1, 0, 0, 0.0),
        )

    def test_it_is_paged_and_ties_are_ordered_by_name(self):
        make_enquiry(self.other_training)
        make_enquiry(self.training)
        page = self.client.get(self.URL, {"limit": 1}).data
        self.assertEqual([row["institute"]["name"] for row in page["results"]], ["Alpha Institute"])
        self.assertIsNotNone(page["next"])
        rest = self.client.get(self.URL, {"limit": 1, "offset": 1}).data
        self.assertEqual([row["institute"]["name"] for row in rest["results"]], ["Beta Institute"])


class EnquiryListPeriodTests(AdminReportTestCase):
    LIST = ROOT + "enquiries/"

    def setUp(self):
        super().setUp()
        make_enquiry(self.training)
        make_enquiry_days_ago(self.training, 20)

    def test_without_a_period_nothing_is_filtered(self):
        self.assertEqual(self.client.get(self.LIST).data["count"], 2)

    def test_a_period_keeps_only_enquiries_created_in_it(self):
        self.assertEqual(self.client.get(self.LIST, {"period": "last-7-days"}).data["count"], 1)
        self.assertEqual(self.client.get(self.LIST, {"period": "last-90-days"}).data["count"], 2)

    def test_the_summary_follows_the_period(self):
        res = self.client.get(self.LIST + "summary/", {"period": "last-7-days"})
        self.assertEqual(res.data, {"total": 1, "converted": 0})

    def test_an_unknown_period_is_a_400(self):
        self.assertEqual(self.client.get(self.LIST, {"period": "nope"}).status_code, 400)


class PeriodsTests(AdminReportTestCase):
    def test_the_options_and_the_default(self):
        data = self.client.get(REPORTS + "periods/").data
        self.assertEqual(data["default"], "last-month")
        self.assertEqual(
            data["options"],
            [
                {"value": "last-7-days", "label": "Last 7 days"},
                {"value": "last-month", "label": "Last month"},
                {"value": "this-month", "label": "This month"},
                {"value": "last-90-days", "label": "90 days"},
            ],
        )


class QueryCountTests(AdminReportTestCase):
    def test_every_route_costs_a_constant_number_of_queries(self):
        urls = ROUTES + (
            REPORTS + "trend/?period=last-90-days",
            REPORTS + "breakdown/?by=category",
            REPORTS + "breakdown/?by=training",
        )
        make_enquiry(self.training)
        self.client.get(ROUTES[0])  # warm the permission cache, which is loaded once per user
        before = {url: count_queries(lambda url=url: self.client.get(url)) for url in urls}
        for i in range(8):
            institute, _, _ = approved_institute(f"Institute {i}", f"i{i}@example.com", code=10 + i)
            training = make_training(
                institute, category=make_category(f"Sub{i}", f"Top{i}"), title=f"Course {i}"
            )
            make_enquiry(training)
            make_enquiry(self.training)
        for url, expected in before.items():
            with self.subTest(url=url):
                self.assertEqual(count_queries(lambda url=url: self.client.get(url)), expected)
