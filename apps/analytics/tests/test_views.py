import os
from datetime import date
from unittest import mock, skipIf

from django.conf import settings
from django.core.cache import cache
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.analytics import services
from apps.analytics.models import TrainingViewDaily
from apps.analytics.tests.helpers import make_views
from apps.app_key.models import DistributedAppKey
from apps.enquiries.tests.helpers import approved_institute, make_training, reset_throttles
from apps.institutes.constants import InstituteStatus
from apps.institutes.models import Institute
from apps.training.constants import TrainingStatus

URL = "/api/v1/analytics/views/"
FRONTEND = settings.CORS_ALLOWED_ORIGINS[0]


def views_of(training):
    return sum(TrainingViewDaily.objects.filter(training=training).values_list("views", flat=True))


class BeaconTestCase(APITestCase):
    def setUp(self):
        reset_throttles()
        cache.delete_pattern("analytics_view_*")  # never cache.clear(): see CLAUDE.md
        self.institute, _, _ = approved_institute()
        self.training = make_training(self.institute, title="Alpha course")
        # the beacon needs our frontend's origin (or an App-Key): send what its browser sends
        self.client.credentials(HTTP_ORIGIN=FRONTEND)

    def tearDown(self):
        cache.delete_pattern("analytics_view_*")

    def beacon(self, training=None, **extra):
        slug = (training or self.training).slug
        return self.client.post(URL, {"training": slug}, format="json", **extra)


class AccessTests(BeaconTestCase):
    def test_our_frontends_origin_is_enough(self):
        res = self.beacon()
        self.assertEqual((res.status_code, res.data), (200, {"counted": True}))

    def test_an_app_key_is_enough(self):
        key = DistributedAppKey.objects.create(client_name="Android", remarks="app")
        self.client.credentials(HTTP_APP_KEY=str(key.app_key))
        self.assertEqual(self.beacon().status_code, 200)
        self.assertEqual(views_of(self.training), 1)

    def test_no_origin_and_no_key_is_a_403_and_counts_nothing(self):
        for credentials in ({}, {"HTTP_ORIGIN": "https://other.example"}):
            with self.subTest(credentials=credentials):
                self.client.credentials(**credentials)
                self.assertEqual(self.beacon().status_code, 403)
        self.assertEqual(views_of(self.training), 0)

    def test_only_post_is_allowed(self):
        for method in ("get", "put", "patch", "delete"):
            with self.subTest(method=method):
                self.assertEqual(getattr(self.client, method)(URL).status_code, 405)


class CountingTests(BeaconTestCase):
    def test_the_first_view_counts_and_the_same_visitor_does_not(self):
        self.assertEqual(self.beacon().data, {"counted": True})
        res = self.beacon()
        self.assertEqual((res.status_code, res.data), (200, {"counted": False}))
        self.assertEqual(views_of(self.training), 1)

    def test_another_browser_or_address_is_another_visitor(self):
        self.beacon(HTTP_USER_AGENT="Firefox")
        self.assertTrue(self.beacon(HTTP_USER_AGENT="Chrome").data["counted"])
        self.assertTrue(self.beacon(HTTP_USER_AGENT="Chrome", REMOTE_ADDR="10.0.0.2").data["counted"])
        self.assertEqual(views_of(self.training), 3)
        # still one row for the day: the count is incremented, not repeated
        self.assertEqual(TrainingViewDaily.objects.filter(training=self.training).count(), 1)

    def test_each_training_counts_separately_for_the_same_visitor(self):
        other = make_training(self.institute, title="Second course")
        self.assertTrue(self.beacon().data["counted"])
        self.assertTrue(self.beacon(other).data["counted"])
        self.assertEqual((views_of(self.training), views_of(other)), (1, 1))

    def test_the_next_day_counts_again(self):
        monday, tuesday = date(2026, 12, 7), date(2026, 12, 8)
        visitor = {"ip": "1.1.1.1", "user_agent": "Firefox"}
        self.assertTrue(services.record_view(self.training, today=monday, **visitor))
        self.assertFalse(services.record_view(self.training, today=monday, **visitor))
        self.assertTrue(services.record_view(self.training, today=tuesday, **visitor))
        rows = TrainingViewDaily.objects.filter(training=self.training).order_by("day")
        self.assertEqual([(row.day, row.views) for row in rows], [(monday, 1), (tuesday, 1)])

    def test_a_view_that_loses_the_race_to_create_the_row_still_counts(self):
        today = timezone.localdate()
        make_views(self.training, 1, day=today)  # the other request already created today's row
        real_filter = TrainingViewDaily.objects.filter

        class FirstUpdateMisses:
            """Today's row was not there yet when this request looked, so its UPDATE found nothing;
            the INSERT then hits the unique constraint and the view is added to the row instead."""

            def __init__(self, rows):
                self.rows, self.missed = rows, False

            def update(self, **kwargs):
                if not self.missed:
                    self.missed = True
                    return 0
                return self.rows.update(**kwargs)

        with mock.patch.object(
            TrainingViewDaily.objects,
            "filter",
            side_effect=lambda **kwargs: FirstUpdateMisses(real_filter(**kwargs)),
        ):
            counted = services.record_view(self.training, ip="1.1.1.1", user_agent="Firefox")
        self.assertTrue(counted)
        self.assertEqual(TrainingViewDaily.objects.get(training=self.training, day=today).views, 2)


class NoIdentityTests(BeaconTestCase):
    def test_the_redis_key_never_holds_the_visitor_and_expires_within_a_day(self):
        self.beacon(HTTP_USER_AGENT="SecretBrowser/1.0", REMOTE_ADDR="203.0.113.7")
        keys = cache.keys("analytics_view_*")
        self.assertEqual(len(keys), 1)
        key = keys[0]
        self.assertTrue(key.startswith(f"analytics_view_{self.training.pk}_"))
        self.assertNotIn("203.0.113.7", key)
        self.assertNotIn("SecretBrowser", key)
        self.assertTrue(0 < cache.ttl(key) <= services.VIEW_DEDUPE_SECONDS)

    def test_the_database_row_holds_only_a_count(self):
        self.beacon(HTTP_USER_AGENT="SecretBrowser/1.0", REMOTE_ADDR="203.0.113.7")
        row = TrainingViewDaily.objects.get()
        stored = {name: getattr(row, name) for name in ("training_id", "day", "views")}
        self.assertEqual(stored, {"training_id": self.training.pk, "day": timezone.localdate(), "views": 1})


def with_proxies(count):
    """The settings of a deploy that has `count` proxies in front of Django (DRF reloads its own
    settings when REST_FRAMEWORK changes)."""
    return override_settings(REST_FRAMEWORK={**settings.REST_FRAMEWORK, "NUM_PROXIES": count})


class ClientAddressTests(BeaconTestCase):
    """The visitor's address comes from `NUM_PROXIES`, so a faked X-Forwarded-For header cannot make a
    new visitor (the same address feeds the throttles)."""

    @skipIf(os.environ.get("NUM_PROXIES"), "NUM_PROXIES is set in this environment")
    def test_the_default_ignores_the_forwarded_for_header(self):
        self.assertEqual(settings.REST_FRAMEWORK["NUM_PROXIES"], 0)
        first = self.beacon(HTTP_X_FORWARDED_FOR="9.9.9.9")
        second = self.beacon(HTTP_X_FORWARDED_FOR="8.8.8.8")  # another fake, the same REMOTE_ADDR
        self.assertEqual((first.data["counted"], second.data["counted"]), (True, False))
        self.assertEqual(views_of(self.training), 1)

    @with_proxies(1)
    def test_behind_one_proxy_only_the_address_it_added_counts(self):
        # the visitor's address is the last one; whatever they typed in front of it is ignored
        first = self.beacon(HTTP_X_FORWARDED_FOR="9.9.9.9, 203.0.113.7")
        faked = self.beacon(HTTP_X_FORWARDED_FOR="8.8.8.8, 203.0.113.7")
        other = self.beacon(HTTP_X_FORWARDED_FOR="8.8.8.8, 203.0.113.8")  # a real second visitor
        self.assertEqual(
            (first.data["counted"], faked.data["counted"], other.data["counted"]),
            (True, False, True),
        )
        self.assertEqual(views_of(self.training), 2)

    @with_proxies(2)
    def test_behind_two_proxies_the_second_from_the_right_counts(self):
        first = self.beacon(HTTP_X_FORWARDED_FOR="9.9.9.9, 203.0.113.7, 10.0.0.1")
        same = self.beacon(HTTP_X_FORWARDED_FOR="1.1.1.1, 203.0.113.7, 10.0.0.2")
        self.assertEqual((first.data["counted"], same.data["counted"]), (True, False))


class ValidationTests(BeaconTestCase):
    def assertNothingCounted(self):
        self.assertEqual(TrainingViewDaily.objects.count(), 0)
        self.assertEqual(cache.keys("analytics_view_*"), [])

    def test_only_a_public_training_is_counted(self):
        draft = make_training(self.institute, title="Draft", status=TrainingStatus.DRAFT)
        unpublished = make_training(
            self.institute, title="Unpublished", status=TrainingStatus.UNPUBLISHED
        )
        other_institute, _, _ = approved_institute("Beta Institute", "beta@example.com", code=2)
        elsewhere = make_training(other_institute, title="Elsewhere")
        Institute.objects.filter(pk=other_institute.pk).update(status=InstituteStatus.PENDING)
        for training in (draft, unpublished, elsewhere):
            with self.subTest(training=training.title):
                res = self.beacon(training)
                self.assertEqual(res.status_code, 400)
                self.assertIn("training", res.data)
        self.assertNothingCounted()

    def test_an_unknown_or_missing_training_is_a_400(self):
        for body in ({"training": "no-such-training"}, {}):
            with self.subTest(body=body):
                self.assertEqual(self.client.post(URL, body, format="json").status_code, 400)
        self.assertNothingCounted()


class ThrottleTests(BeaconTestCase):
    def test_the_scope_has_a_rate(self):
        # a scope with no rate makes every request a 500 (see CLAUDE.md)
        self.assertIn("training_view", settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"])

    def test_one_address_is_limited_per_hour(self):
        rate = settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["training_view"]
        limit = int(rate.split("/")[0])
        for _ in range(limit):
            self.assertEqual(self.beacon().status_code, 200)
        self.assertEqual(self.beacon().status_code, 429)
