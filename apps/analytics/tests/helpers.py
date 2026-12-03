from datetime import timedelta

from django.utils import timezone

from apps.enquiries.models import Enquiry
from apps.enquiries.tests.helpers import make_enquiry


def make_enquiry_days_ago(training, days, **overrides):
    """An enquiry created `days` days ago. `created_at` is auto_now_add, so it is moved afterwards;
    `update()` skips the auto field. A whole number of days keeps the Nepal time of day (no DST)."""
    enquiry = make_enquiry(training, **overrides)
    Enquiry.objects.filter(pk=enquiry.pk).update(
        created_at=timezone.now() - timedelta(days=days)
    )
    return enquiry
