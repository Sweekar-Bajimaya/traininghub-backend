from django.db.models import (
    Count,
    DateTimeField,
    F,
    Func,
    IntegerField,
    Max,
    OuterRef,
    Q,
    Subquery,
)
from django.db.models.functions import Coalesce

from apps.institutes import services as institute_services
from apps.institutes.constants import DocumentStatus, InstituteStatus
from apps.institutes.models import Institute, InstituteDocument, InstituteStatusLog
from apps.training import services as training_services
from apps.training.constants import TrainingStatus
from apps.training.models import Training

_STATUS_LABELS = dict(InstituteStatus.CHOICES)
# the dashboard's "Needs your review" list
REVIEW_QUEUE_DEFAULT_LIMIT = 5
REVIEW_QUEUE_MAX_LIMIT = 20


def _event(type_, title, body, at, *, by=None, **extra):
    return {
        "type": type_,
        "title": title,
        "body": body,
        "at": at,
        "by": by,
        "from_status": None,
        "to_status": None,
        "reason": "",
        "training": None,
        **extra,
    }


def institute_activity(institute):
    """The review page timeline, newest first: when the institute registered, every status change
    (who, why), everything an admin did on its behalf, and each training it submitted. Training
    approvals and rejections will join once trainings keep a status log of their own.

    History starts when the log table was added: an institute whose status changed before that
    has no log rows (and no backfill), so its timeline starts at REGISTERED."""
    events = [
        _event(
            "REGISTERED",
            "Registered",
            "Submitted the registration details",
            institute.created_at,
        )
    ]

    logs = (
        institute.status_logs.select_related("changed_by")
        .only(
            "institute",
            "from_status",
            "to_status",
            "reason",
            "created_at",
            "changed_by",
            "changed_by__full_name",
            "changed_by__email",
        )
        .order_by("created_at", "pk")
    )
    for log in logs:
        by = None
        if log.changed_by_id:
            by = log.changed_by.full_name or log.changed_by.email
        events.append(
            _event(
                "STATUS_CHANGED",
                f"Status changed to {_STATUS_LABELS.get(log.to_status, log.to_status)}",
                log.reason or (f"By {by}" if by else ""),
                log.created_at,
                by=by,
                from_status=log.from_status,
                to_status=log.to_status,
                reason=log.reason,
            )
        )
    admin_logs = institute.admin_logs.select_related("by").order_by("created_at", "pk")
    for log in admin_logs:
        by = (log.by.full_name or log.by.email) if log.by_id else None
        events.append(
            _event(
                "ADMIN_ACTION",
                log.get_action_display(),
                " \u00b7 ".join(filter(None, [log.detail, f"By {by}" if by else ""])),
                log.created_at,
                by=by,
            )
        )
    trainings = (
        Training.objects.filter(institute=institute)
        .exclude(status=TrainingStatus.DRAFT)
        .only("slug", "title", "status", "created_at")
    )
    for training in trainings:
        events.append(
            _event(
                "TRAINING_CREATED",
                training.title,
                f"{training.title} \u2014 {training.get_status_display()}",
                training.created_at,
                training={
                    "slug": training.slug,
                    "title": training.title,
                    "status": training.status,
                },
            )
        )

    events.sort(key=lambda event: event["at"], reverse=True)
    return events


def pending_documents_count():
    """Documents of the institute waiting for an admin (new, or rejected and uploaded again).
    A correlated subquery, so there is no join fan-out. Shared by the institutes list and the
    review queue."""
    counted = (
        InstituteDocument.objects.filter(
            institute=OuterRef("pk"), status__in=DocumentStatus.AWAITING_REVIEW
        )
        .order_by()
        .annotate(n=Func(F("pk"), function="COUNT", output_field=IntegerField()))
    )
    return Coalesce(Subquery(counted.values("n"), output_field=IntegerField()), 0)


def _reuploaded_documents():
    """Approved institutes with a document the owner uploaded again after an admin rejected it. The
    institute's status does not change on a re-upload, so the cards never count it. Only RE_UPLOADED:
    a plain PENDING document of an approved institute was never rejected, it is just not verified."""
    awaiting = Q(documents__status=DocumentStatus.RE_UPLOADED)
    return (
        Institute.objects.filter(status=InstituteStatus.APPROVED)
        .annotate(
            reuploaded_count=Count("documents", filter=awaiting),
            reuploaded_at=Max("documents__modified_at", filter=awaiting),
        )
        .filter(reuploaded_count__gt=0)
    )


def _institute_items(limit):
    """PENDING institutes, the same rule as the card. RESUBMITTED when the owner answered an info
    request or re-applied (a log row into PENDING exists, and its time is the waiting-since); a new
    registration writes no log row, so its time is the registration date."""
    resubmitted_at = Subquery(
        InstituteStatusLog.objects.filter(
            institute=OuterRef("pk"), to_status=InstituteStatus.PENDING
        )
        .order_by("-created_at")
        .values("created_at")[:1],
        output_field=DateTimeField(),
    )
    rows = (
        Institute.objects.filter(status=InstituteStatus.PENDING)
        .annotate(
            documents_count=pending_documents_count(),
            resubmitted_at=resubmitted_at,
            since=Coalesce("resubmitted_at", "created_at"),
        )
        .order_by("-since", "-pk")[:limit]
    )
    return [
        {
            "type": "INSTITUTE",
            "reason": "RESUBMITTED" if row.resubmitted_at else "NEW",
            "slug": row.slug,
            "title": row.name,
            "institute_name": None,
            "documents_count": row.documents_count,
            "since": row.since,
        }
        for row in rows
    ]


def _document_items(limit):
    rows = _reuploaded_documents().order_by("-reuploaded_at", "-pk")[:limit]
    return [
        {
            "type": "INSTITUTE",
            "reason": "DOCUMENTS_REUPLOADED",
            "slug": row.slug,
            "title": row.name,
            "institute_name": None,
            "documents_count": row.reuploaded_count,
            "since": row.reuploaded_at,
        }
        for row in rows
    ]


def _training_reason(training):
    """Trainings keep no status log, so the reason is read from what a submit leaves behind: the
    reviewer's feedback stays on a resubmitted training (only an approval clears it), and
    `published_at` marks one that was live before it went back to review."""
    if training.review_feedback:
        return "RESUBMITTED"
    return "EDITED" if training.published_at else "NEW"


def _training_items(limit):
    """SUBMITTED trainings, the same rule as the card. `modified_at` is the submit time: a submitted
    training cannot be edited while it waits, and the search refreshes use update()."""
    rows = (
        Training.objects.filter(status=TrainingStatus.SUBMITTED)
        .select_related("institute")
        .order_by("-modified_at", "-pk")[:limit]
    )
    return [
        {
            "type": "TRAINING",
            "reason": _training_reason(row),
            "slug": row.slug,
            "title": row.title,
            "institute_name": row.institute.name,
            "documents_count": None,
            "since": row.modified_at,
        }
        for row in rows
    ]


def review_queue(user, limit=REVIEW_QUEUE_DEFAULT_LIMIT):
    """What waits for an admin, newest first. Institute items need `manage_institutes` and trainings
    `manage_trainings`; a kind the caller may not see is left out of the items and of `counts`.
    `counts` is not cut by `limit` and uses the cards' own definitions (`admin_counts`), so the two
    always agree. The top `limit` of each kind is enough: the overall top `limit` is inside it."""
    counts, items = {}, []
    if user.has_perm("users.manage_institutes"):
        counts["institutes"] = institute_services.admin_counts(Institute.objects.all())[
            "pending"
        ]
        counts["documents"] = _reuploaded_documents().count()
        items += _institute_items(limit) + _document_items(limit)
    if user.has_perm("users.manage_trainings"):
        counts["trainings"] = training_services.admin_counts(Training.objects.all())[
            "pending_review"
        ]
        items += _training_items(limit)
    items.sort(key=lambda item: item["since"], reverse=True)
    return {"total": sum(counts.values()), "counts": counts, "results": items[:limit]}
