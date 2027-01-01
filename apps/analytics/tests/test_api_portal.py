from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from apps.team.tests.helpers import builtin
from apps.analytics.tests.helpers import make_enquiry_days_ago, make_views
from apps.enquiries.constants import EnquiryStatus
from apps.enquiries.tests.helpers import (
    PASSWORD,
    User,
    approved_institute,
    count_queries,
    make_admin,
    make_enquiry,
    make_training,
)
from apps.institutes.constants import MemberRole
from apps.institutes.models import InstituteMember
from apps.training.constants import TrainingStatus
from apps.users.constants import Role

PORTAL = "/api/v1/institute/analytics/"
ROUTES = tuple(PORTAL + path for path in ("summary/", "trend/", "trainings/", "periods/"))
S = EnquiryStatus


class PortalTestCase(APITestCase):
    def setUp(self):
        self.institute, self.owner, _ = approved_institute()
        self.staff = User.objects.create_user(
            "staff@example.com", PASSWORD, full_name="Sujata M.", role=Role.INSTITUTE_STAFF, access_role=builtin("manager"))
        InstituteMember.objects.create(
            user=self.staff, institute=self.institute, role=MemberRole.STAFF
        )
        self.training = make_training(self.institute, title="Alpha course")
        self.other_institute, self.other_owner, _ = approved_institute(
            "Beta Institute", "beta@example.com", code=2
        )
        self.other_training = make_training(self.other_institute, title="Beta course")
        self.client.force_authenticate(self.staff)


class AccessTests(PortalTestCase):
    def test_access_matrix(self):
        admin = make_admin("admin@example.com", permissions=("enquiries", "reports",))
        # staff and owner may read; an admin and an anonymous caller may not
        for user, expected in ((None, 401), (admin, 403), (self.staff, 200), (self.owner, 200)):
            self.client.force_authenticate(user)
            for url in ROUTES:
                with self.subTest(user=getattr(user, "email", "anonymous"), url=url):
                    self.assertEqual(self.client.get(url).status_code, expected)

    def test_the_analytics_are_read_only(self):
        for url in ROUTES:
            for method in ("post", "put", "patch", "delete"):
                with self.subTest(url=url, method=method):
                    res = getattr(self.client, method)(url, {}, format="json")
                    self.assertEqual(res.status_code, 405)


class IsolationTests(PortalTestCase):
    def test_another_institutes_enquiries_never_show(self):
        make_enquiry(self.training)
        make_enquiry(self.training)
        for _ in range(3):
            make_enquiry(self.other_training)
        self.assertEqual(self.client.get(PORTAL + "summary/").data["total"], 2)
        trend = self.client.get(PORTAL + "trend/", {"period": "last-7-days"}).data
        self.assertEqual(trend["total"], 2)
        rows = self.client.get(PORTAL + "trainings/").data["results"]
        self.assertEqual([row["training"]["title"] for row in rows], ["Alpha course"])
        # and the other way round
        self.client.force_authenticate(self.other_owner)
        self.assertEqual(self.client.get(PORTAL + "summary/").data["total"], 3)


class SummaryTests(PortalTestCase):
    URL = PORTAL + "summary/"

    def test_an_empty_institute_reads_zero_and_null_rates(self):
        data = self.client.get(self.URL).data
        self.assertEqual((data["total"], data["converted"]), (0, 0))
        self.assertIsNone(data["conversion_rate"])
        self.assertEqual(data["page_views"], 0)
        self.assertEqual(len(data["by_status"]), 7)
        self.assertTrue(all(row["count"] == 0 and row["share"] == 0.0 for row in data["by_status"]))

    def test_page_views_count_only_the_approved_trainings_of_this_institute(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        make_views(self.training, 4)
        make_views(self.training, 3, day=yesterday)  # another day of the same training
        make_views(
            make_training(self.institute, title="Hidden", status=TrainingStatus.UNPUBLISHED), 50
        )  # no longer approved
        make_views(self.other_training, 100)  # another institute
        self.assertEqual(self.client.get(self.URL).data["page_views"], 7)

    def test_the_numbers_and_the_status_split(self):
        make_enquiry(self.training)
        make_enquiry(self.training)
        make_enquiry(self.training, status=S.CONTACTED)
        make_enquiry(self.training, status=S.CONVERTED)
        data = self.client.get(self.URL).data
        self.assertEqual((data["total"], data["converted"], data["conversion_rate"]), (4, 1, 25.0))
        # every status, in the portal's order, with its label and share of the total
        self.assertEqual([row["status"] for row in data["by_status"]], list(S.VALUES))
        by_status = {row["status"]: row for row in data["by_status"]}
        self.assertEqual(by_status["NEW"], {"status": "NEW", "label": "New", "count": 2, "share": 50.0})
        self.assertEqual(by_status["CONTACTED"]["share"], 25.0)
        self.assertEqual(by_status["CONVERTED"]["share"], 25.0)
        self.assertEqual(by_status["CLOSED"]["count"], 0)
        self.assertEqual(sum(row["count"] for row in data["by_status"]), data["total"])

    def test_it_is_all_time(self):
        make_enquiry_days_ago(self.training, 200)
        self.assertEqual(self.client.get(self.URL).data["total"], 1)

    def test_it_agrees_with_the_dashboard_summary(self):
        make_enquiry(self.training)
        make_enquiry(self.training, status=S.INTERESTED)
        make_enquiry(self.training, status=S.CONVERTED)
        new = self.client.get(self.URL).data
        old = self.client.get("/api/v1/institute/summary/").data["enquiries"]
        self.assertEqual(new["total"], old["total"])
        self.assertEqual({row["status"]: row["count"] for row in new["by_status"]}, old["by_status"])


class TrendTests(PortalTestCase):
    URL = PORTAL + "trend/"

    def test_the_default_is_last_month_by_day(self):
        data = self.client.get(self.URL).data
        self.assertEqual(data["period"]["value"], "last-month")
        self.assertEqual(data["interval"], "day")

    def test_it_honours_the_period_and_the_interval(self):
        make_enquiry(self.training)
        make_enquiry_days_ago(self.training, 20)
        data = self.client.get(self.URL, {"period": "last-7-days"}).data
        self.assertEqual((data["total"], data["current"], len(data["series"])), (1, 1, 7))
        weekly = self.client.get(self.URL, {"period": "last-90-days"}).data
        self.assertEqual((weekly["interval"], len(weekly["series"]), weekly["total"]), ("week", 13, 2))

    def test_bad_input_is_a_400(self):
        for params in ({"period": "nope"}, {"interval": "month"}):
            with self.subTest(params=params):
                self.assertEqual(self.client.get(self.URL, params).status_code, 400)


class TrainingTableTests(PortalTestCase):
    URL = PORTAL + "trainings/"

    def test_rows_most_enquiries_first(self):
        second = make_training(self.institute, title="Second course")
        make_enquiry(second)
        for status in (S.NEW, S.NEW, S.CONVERTED):
            make_enquiry(self.training, status=status)
        data = self.client.get(self.URL).data
        self.assertEqual(data["count"], 2)
        first, other = data["results"]
        self.assertEqual(
            first["training"],
            {"id": self.training.pk, "slug": self.training.slug, "title": "Alpha course"},
        )
        self.assertEqual(
            (first["enquiries"], first["converted"], first["conversion_rate"]), (3, 1, 33.3)
        )
        self.assertEqual((other["enquiries"], other["conversion_rate"]), (1, 0.0))
        # no views yet: a count of 0, and no rate (a share of nothing)
        self.assertEqual(first["views"], 0)
        self.assertIsNone(first["enquiry_rate"])

    def test_a_training_with_views_and_no_enquiry_still_shows(self):
        make_views(self.training, 10)
        data = self.client.get(self.URL).data
        self.assertEqual(data["count"], 1)
        row = data["results"][0]
        self.assertEqual(row["training"]["title"], "Alpha course")
        self.assertEqual((row["enquiries"], row["views"]), (0, 10))
        self.assertEqual(row["enquiry_rate"], 0.0)  # viewed, never enquired
        self.assertIsNone(row["conversion_rate"])  # no enquiries to convert

    def test_the_enquiry_rate_is_enquiries_over_views(self):
        make_views(self.training, 5)
        make_views(self.training, 3, day=timezone.localdate() - timedelta(days=1))
        make_enquiry(self.training)
        make_enquiry(self.training)
        row = self.client.get(self.URL).data["results"][0]
        self.assertEqual((row["enquiries"], row["views"], row["enquiry_rate"]), (2, 8, 25.0))

    def test_enquiries_come_first_then_views_and_a_quiet_training_is_left_out(self):
        viewed = make_training(self.institute, title="Viewed only")
        make_training(self.institute, title="Quiet")  # no enquiry and no view
        make_views(viewed, 100)
        make_enquiry(self.training)
        titles = [row["training"]["title"] for row in self.client.get(self.URL).data["results"]]
        self.assertEqual(titles, ["Alpha course", "Viewed only"])

    def test_another_institutes_views_do_not_show(self):
        make_views(self.other_training, 100)
        make_enquiry(self.training)
        data = self.client.get(self.URL).data
        self.assertEqual([row["views"] for row in data["results"]], [0])

    def test_it_is_paged(self):
        make_enquiry(self.training)
        make_enquiry(make_training(self.institute, title="Second course"))
        page = self.client.get(self.URL, {"limit": 1}).data
        self.assertEqual((page["count"], len(page["results"])), (2, 1))
        self.assertIsNotNone(page["next"])


class PeriodsTests(PortalTestCase):
    def test_the_options_and_the_default(self):
        data = self.client.get(PORTAL + "periods/").data
        self.assertEqual(data["default"], "last-month")
        self.assertEqual(
            [option["value"] for option in data["options"]],
            ["last-7-days", "last-month", "this-month", "last-90-days"],
        )


class QueryCountTests(PortalTestCase):
    def test_every_route_costs_a_constant_number_of_queries(self):
        urls = ROUTES + (PORTAL + "trend/?period=last-90-days",)
        make_enquiry(self.training)
        self.client.get(ROUTES[0])  # warm the cached membership, which is loaded once per user
        before = {url: count_queries(lambda url=url: self.client.get(url)) for url in urls}
        for i in range(8):
            training = make_training(self.institute, title=f"Course {i}")
            make_enquiry(training)
            make_enquiry(self.training)
            make_views(training, 3)  # views are summed per row too: still no query per row
        for url, expected in before.items():
            with self.subTest(url=url):
                self.assertEqual(count_queries(lambda url=url: self.client.get(url)), expected)
