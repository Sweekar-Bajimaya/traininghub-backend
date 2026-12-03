from datetime import timedelta

from django.utils import timezone

from apps.analytics.models import TrainingViewDaily
from apps.enquiries.models import Enquiry
from apps.enquiries.tests.helpers import make_enquiry


def make_views(training, views, day=None):
    """A training's view count for one day (today by default). One row per training per day, like
    `services.record_view` writes it, so call it once per day."""
    return TrainingViewDaily.objects.create(
        training=training, day=day or timezone.localdate(), views=views
    )


def make_enquiry_days_ago(training, days, **overrides):
    """An enquiry created `days` days ago. `created_at` is auto_now_add, so it is moved afterwards;
    `update()` skips the auto field. A whole number of days keeps the Nepal time of day (no DST)."""
    enquiry = make_enquiry(training, **overrides)
    Enquiry.objects.filter(pk=enquiry.pk).update(
        created_at=timezone.now() - timedelta(days=days)
    )
    return enquiry
