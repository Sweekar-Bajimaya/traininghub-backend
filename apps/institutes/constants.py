class InstituteStatus:
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    INFO_REQUESTED = "INFO_REQUESTED"
    SUSPENDED = "SUSPENDED"

    CHOICES = (
        (PENDING, "Pending"),
        (APPROVED, "Approved"),
        (REJECTED, "Rejected"),
        (INFO_REQUESTED, "Info requested"),
        (SUSPENDED, "Suspended"),
    )
    TRANSITIONS = {
        PENDING: {APPROVED, REJECTED, INFO_REQUESTED},
        INFO_REQUESTED: {PENDING},
        REJECTED: {PENDING},  # a rejected institute can re-apply
        APPROVED: {SUSPENDED},
        SUSPENDED: {APPROVED},
    }
    REASON_REQUIRED = {REJECTED, INFO_REQUESTED, SUSPENDED}


class InstituteType:
    PRIVATE_TRAINING_AFFILIATED = "PRIVATE_TRAINING_AFFILIATED"
    CTEVT_AFFILIATED = "CTEVT_AFFILIATED"
    VOCATIONAL_TRAINING = "VOCATIONAL_TRAINING"
    LANGUAGE_SCHOOL = "LANGUAGE_SCHOOL"
    COMPANY = "COMPANY"
    NGO_INGO = "NGO_INGO"
    GOVERNMENT = "GOVERNMENT"

    CHOICES = (
        (PRIVATE_TRAINING_AFFILIATED, "Private Training Affiliated"),
        (CTEVT_AFFILIATED, "CTEVT Affiliated"),
        (VOCATIONAL_TRAINING, "Vocational Training"),
        (LANGUAGE_SCHOOL, "Language School"),
        (COMPANY, "Company"),
        (NGO_INGO, "NGO/INGO"),
        (GOVERNMENT, "Government"),
    )


class AdminAction:
    """What admin did on behalf of an institute ('InstituteAdminLog.action')."""

    PROFILE_EDITED = "PROFILE_EDITED"
    DOCUMENT_UPLOADED = "DOCUMENT_UPLOADED"
    DOCUMENT_REPLACED = "DOCUMENT_REPLACED"
    TRAINING_ADDED = "TRAINING_ADDED"
    TRAINING_EDITED = "TRAINING_EDITED"
    TRAINING_PUBLISHED = "TRAINING_PUBLISHED"
    TRAINING_SUBMITTED = "TRAINING_SUBMITTED"

    CHOICES = (
        (PROFILE_EDITED, "Details edited by admin"),
        (DOCUMENT_UPLOADED, "Document uploaded by admin"),
        (DOCUMENT_REPLACED, "Document replaced by admin"),
        (TRAINING_ADDED, "Training added by admin"),
        (TRAINING_EDITED, "Training edited by admin"),
        (TRAINING_PUBLISHED, "Training published by admin"),
        (TRAINING_SUBMITTED, "Training submitted by admin"),
    )


class MemberRole:
    OWNER = "OWNER"
    STAFF = "STAFF"
    CHOICES = ((OWNER, "Owner"), (STAFF, "Staff"))


class DocumentStatus:
    PENDING, VERIFIED, REJECTED = "PENDING", "VERIFIED", "REJECTED"
    RE_UPLOADED = "RE_UPLOADED"  # a rejected document the institute has uploaded again
    AWAITING_REVIEW = (
        PENDING,
        RE_UPLOADED,
    )  # documents an admin still has to look at: new uploads, and rejected ones uploaded again
    CHOICES = (
        (PENDING, "Pending"),
        (VERIFIED, "Verified"),
        (REJECTED, "Rejected"),
        (RE_UPLOADED, "Re-uploaded"),
    )


class InvitationStatus:
    PENDING, ACCEPTED, REVOKED = "PENDING", "ACCEPTED", "REVOKED"
    CHOICES = ((PENDING, "Pending"), (ACCEPTED, "Accepted"), (REVOKED, "Revoked"))


# what `institute/action-required/` counts as a finished profile section
DESCRIPTION_MIN_LENGTH = 150  # characters
GALLERY_MIN_PHOTOS = 4
SOCIAL_LINKS_MIN = 2
