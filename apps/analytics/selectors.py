from datetime import timedelta

from django.db.models import F, Q
from django.db.models.aggregates import Count
from django.db.models.functions import Coalesce, TruncDate

from apps.analytics import services
from apps.analytics.constants import WEEK_DAYS, ReportPeriod, TrendInterval
from apps.enquiries import services as enquiry_services
from apps.enquiries.constants import EnquiryStatus

STATUS_LABELS = dict(EnquiryStatus.CHOICES)


def enquiry_trend(enquiries, period=ReportPeriod.DEFAULT, interval=None, today=None):
    """Enquiries created per day or per week in `period`, zero-filled, in one query. The count is
    grouped by local day (TruncDate uses the current time zone, Asia/Kathmandu) and folded into
    weeks in Python."""

    interval = interval or TrendInterval.DEFAULT[period]
    first, last = services.period_range(period, today)
    start, end = services.day_bounds(first, last)

    per_day = {
        row["day"]: row["n"]
        for row in enquiries.filter(created_at__gte=start, created_at__lt=end)
        .annotate(day=TruncDate("created_at"))
        .order_by()
        .values("day")
        .annotate(n=Count("pk"))
    }
    series = []
    for b_start, b_end in services.buckets(first, last, interval):
        days = (b_end - b_start).days + 1
        series.append(
            {
                "start": b_start,
                "end": b_end,
                "count": sum(
                    per_day.get(b_start + timedelta(days=i), 0) for i in range(days)
                ),
                "partial": interval == TrendInterval.WEEK and days < WEEK_DAYS,
            }
        )
    counts = [bucket["count"] for bucket in series]
    return {
        "period": {
            "value": period,
            "label": dict(ReportPeriod.CHOICES)[period],
            "start": first,
            "end": last,
        },
        "interval": interval,
        "total": sum(counts),
        "peak": max(counts, default=0),
        "current": counts[-1],
        "series": series,
    }


def admin_summary(enquiries, today=None):
    """The Reports page's cards, in one query. All time, except the two week counts."""
    (this_first, this_last), (prev_first, prev_last) = services.week_windows(today)
    this_start, this_end = services.day_bounds(this_first, this_last)
    prev_start, prev_end = services.day_bounds(prev_first, prev_last)

    counts = enquiries.aggregate(
        total=Count("pk"),
        converted=Count("pk", filter=Q(status=EnquiryStatus.CONVERTED)),
        trainings=Count("training", distinct=True),
        this_week=Count(
            "pk", filter=Q(created_at__gte=this_start, created_at__lt=this_end)
        ),
        last_week=Count(
            "pk", filter=Q(created_at__gte=prev_start, created_at__lt=prev_end)
        ),
    )
    return {
        "total": counts["total"],
        "trainings_with_enquiries": counts["trainings"],
        "converted": counts["converted"],
        "conversion_rate": services.percent(counts["converted"], counts["total"]),
        "this_week": {
            "count": counts["this_week"],
            "start": this_first,
            "end": this_last,
        },
        "last_week": {
            "count": counts["last_week"],
            "start": prev_first,
            "end": prev_last,
        },
        "change_percent": services.change_percent(
            counts["this_week"], counts["last_week"]
        ),
    }


# what each breakdown groups on; a category rolls up to its top-level parent, like ?category= does
GROUPS = {
    "training": (F("training_id"), F("training__title")),
    "institute": (F("institute_id"), F("institute__name")),
    "category": (
        Coalesce("training__category__parent_id", "training__category_id"),
        Coalesce("training__category__parent__name", "training__category__name"),
    ),
}


def breakdown(enquiries, by, limit):
    """The top `limit` groups by enquiry count, with the true total and each group's share of it."""
    group_id, group_name = GROUPS[by]
    rows = (
        enquiries.annotate(group_id=group_id, group_name=group_name)
        .order_by()
        .values("group_id", "group_name")
        .annotate(count=Count("pk"))
        .order_by("-count", "group_name", "group_id")[:limit]
    )
    total = enquiries.count()
    return {
        "by": by,
        "total": total,
        "results": [
            {
                "id": row["group_id"],
                "name": row["group_name"],
                "count": row["count"],
                "share": services.percent(row["count"], total) or 0.0,
            }
            for row in rows
        ],
    }


def institute_conversion(enquiries):
    """One row per institute that has enquiries (all time). `contacted` is "not NEW". The rate is
    worked out by the serializer."""
    return (
        enquiries.order_by()
        .values("institute_id", "institute__slug", "institute__name")
        .annotate(
            enquiries=Count("pk"),
            contacted=Count("pk", filter=~Q(status=EnquiryStatus.NEW)),
            converted=Count("pk", filter=Q(status=EnquiryStatus.CONVERTED)),
        )
        .order_by("-enquiries", "institute__name", "institute_id")
    )


def portal_summary(enquiries):
    """All time, for one institute. `by_status` comes from `enquiries.services.summary`, the call
    behind `institute/summary/`, so the two screens cannot disagree. `page_views` waits for Phase 2."""
    counts = enquiry_services.summary(enquiries)
    total = counts["total"]
    converted = counts["by_status"][EnquiryStatus.CONVERTED]
    return {
        "total": total,
        "converted": converted,
        "conversion_rate": services.percent(converted, total),
        "by_status": [
            {
                "status": status,
                "label": STATUS_LABELS[status],
                "count": counts["by_status"][status],
                "share": services.percent(counts["by_status"][status], total) or 0.0,
            }
            for status in EnquiryStatus.VALUES
        ],
        "page_views": None,
    }


def training_table(enquiries):
    """One row per training that has enquiries (all time). Phase 2 (V3) replaces this with a query
    that starts from the institute's trainings, so a training with views and no enquiry shows too."""
    return (
        enquiries.order_by()
        .values("training_id", "training__slug", "training__title")
        .annotate(
            enquiries=Count("pk"),
            converted=Count("pk", filter=Q(status=EnquiryStatus.CONVERTED)),
        )
        .order_by("-enquiries", "training__title", "training_id")
    )
