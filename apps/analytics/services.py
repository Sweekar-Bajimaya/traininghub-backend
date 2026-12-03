import hashlib
from datetime import datetime, time, timedelta

from django.conf import settings
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone

from apps.analytics.constants import WEEK_DAYS, ReportPeriod, TrendInterval
from apps.analytics.models import TrainingViewDaily

VIEW_DEDUPE_SECONDS = 24 * 60 * 60


def period_range(period, today=None):
    """(first day, last day) of a ReportPeriod, both included, as Nepal dates."""
    today = today or timezone.localdate()
    if period == ReportPeriod.THIS_MONTH:
        return today.replace(day=1), today
    if period == ReportPeriod.LAST_MONTH:
        last = today.replace(day=1) - timedelta(days=1)
        return last.replace(day=1), last
    return today - timedelta(days=ReportPeriod.ROLLING_DAYS[period] - 1), today


def day_bounds(first, last):
    """`[start, end)` as aware datetimes covering the whole local days first..last. Filter with
    created_at__gte=start, created_at__lt=end: a plain range, so an index can serve it."""
    zone = timezone.get_current_timezone()
    start = timezone.make_aware(datetime.combine(first, time.min), zone)
    end = timezone.make_aware(
        datetime.combine(last + timedelta(days=1), time.min), zone
    )
    return start, end


def week_windows(today=None):
    """The "this week vs last week" card: the last 7 days (today included) and the 7 before."""
    today = today or timezone.localdate()
    this_first = today - timedelta(days=WEEK_DAYS - 1)
    last_last = this_first - timedelta(days=1)
    return (this_first, today), (last_last - timedelta(days=WEEK_DAYS - 1), last_last)


def buckets(first, last, interval):
    """[(start, end)], oldest first. Weeks are counted back from `last`, so the newest is always
    full and only the oldest can be short (the series marks it `partial`)."""
    if interval == TrendInterval.DAY:
        return [
            (first + timedelta(days=i),) * 2 for i in range((last - first).days + 1)
        ]
    found, end = [], last
    while end >= first:
        start = max(first, end - timedelta(days=WEEK_DAYS - 1))
        found.append((start, end))
        end = start - timedelta(days=1)
    return found[::-1]


def percent(part, whole):
    """part / whole as a percentage with one decimal; None when there is no whole."""
    return round(part / whole * 100, 1) if whole else None


def change_percent(current, previous):
    """How far `current` moved from `previous`; None when previous is 0 (the card shows "-")."""
    return round((current - previous) / previous * 100, 1) if previous else None


def record_view(training, *, ip, user_agent, today=None):
    """Count one page view unless this visitor already counted this training today. The visitor is
    never stored: the Redis key holds a salted hash, and the salt changes every day."""

    today = today or timezone.localdate()
    seed = f"{settings.SECRET_KEY}:{today.isoformat()}:{ip}:{user_agent}"
    key = f"analytics_view_{training.pk}_{hashlib.sha256(seed.encode()).hexdigest()}"

    if not cache.add(key, 1, timeout=VIEW_DEDUPE_SECONDS):
        return False
    rows = TrainingViewDaily.objects.filter(training=training, day=today)
    if not rows.update(views=F("views") + 1):
        try:
            with transaction.atomic():
                TrainingViewDaily.objects.create(training=training, day=today, views=1)
        except IntegrityError:
            rows.update(views=F("views") + 1)
    return True
