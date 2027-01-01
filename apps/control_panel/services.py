"""What an admin does on behalf of an institute. Each function calls the institute's own service (so
the same rules apply), then records who did it and tells the institute's staff."""

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.institutes import services as institute_services
from apps.institutes.constants import AdminAction
from apps.institutes.models import (
    Institute,
    InstituteAdminLog,
    InstituteCEO,
    InstituteContact,
    InstituteLocation,
    InstituteSocialLink,
)
from apps.notification import services as notification_services
from apps.notification.constants import EventType
from apps.training import services as training_services
from apps.training.constants import TrainingStatus
from apps.users.constants import SocialPlatform


def _log(institute, action, *, by, detail=""):
    InstituteAdminLog.objects.create(
        institute=institute, action=action, detail=detail[:500], by=by
    )


def _changed(instance, values):
    """Only the values that differ from the saved ones."""
    return {
        name: value
        for name, value in values.items()
        if getattr(instance, name) != value
    }


# institutes
def _profile_edited(institute, names, *, by):
    """One save of the page is several requests (text, images, each photo), so the staff are told
    at most once a day; the log has every change."""
    labels = ", ".join(name.replace("_", " ") for name in names)
    _log(institute, AdminAction.PROFILE_EDITED, by=by, detail=labels)
    notification_services.notify(
        EventType.INSTITUTE_EDITED_BY_ADMIN,
        recipients=institute_services.staff_users(institute, permission="profile.view"),
        payload={"institute_name": institute.name, "institute_slug": institute.slug},
        dedupe_key=f"admin_edit:{institute.pk}:{timezone.localdate()}",
    )


def _save_contact(institute, values):
    contact = InstituteContact.objects.filter(institute=institute).first()
    if contact is None:
        website = values.pop("website", None)
        contact = InstituteContact(institute=institute, **values)
        contact.full_clean()  # an old institute without a contact: all required fields needed
        contact.save()
        if website:
            institute_services.update_contact(contact, website=website)
        return [*values, *(["website"] if website else [])]
    changed = _changed(contact, {k: v for k, v in values.items() if k != "website"})
    if "website" in values:
        link = InstituteSocialLink.objects.filter(
            institute=institute, platform=SocialPlatform.WEBSITE
        ).first()
        if (link.url if link else "") != (values["website"] or ""):
            changed["website"] = values["website"]
    if changed:
        institute_services.update_contact(contact, **changed)
    return list(changed)


def _save_main_location(institute, values):
    main = InstituteLocation.objects.filter(
        institute=institute, is_main=True, is_active=True
    ).first()
    if main is None:
        if not {"location", "address"} <= values.keys():
            raise ValidationError(
                {"main_location": "Send the municipality and the address."}
            )
        created = institute_services.add_location(institute, **values)
        if not created.is_main:
            institute_services.set_main_location(created)
        return ["main location"]
    changed = _changed(main, values)
    if changed:
        institute_services.update_location(main, **changed)
    return ["main location"] if changed else []


def _save_ceo(institute, values):
    ceo = InstituteCEO.objects.filter(institute=institute).first() or InstituteCEO()
    changed = _changed(ceo, values)
    if not changed:
        return []
    if not changed.get("name", ceo.name):
        raise ValidationError({"ceo": "Enter the CEO's name."})
    institute_services.save_ceo(institute, **changed)
    return [f"CEO {name}" for name in changed]


def _save_social_links(institute, links):
    """Only the links sent are touched; a blank url removes one. An `other` link is found by its
    label (the portal keeps TikTok and WhatsApp that way)."""
    saved = {
        (
            link.platform,
            link.label.lower() if link.platform == SocialPlatform.OTHER else "",
        ): link
        for link in InstituteSocialLink.objects.filter(institute=institute)
    }
    changed = []
    for item in links:
        platform, label, url = item["platform"], item.get("label", ""), item["url"]
        link = saved.get((platform, label.lower()))
        if (link.url if link else "") == url:
            continue
        if not url:
            link.delete()
        elif link:
            institute_services.update_social_link(link, url=url)
        else:
            institute_services.add_social_link(
                institute, platform=platform, label=label, url=url
            )
        changed.append(label or platform)
    return changed


@transaction.atomic
def edit_institute(
    institute,
    *,
    by,
    contact=None,
    main_location=None,
    ceo=None,
    social_links=None,
    **profile,
):
    """Save the whole edit form, or nothing. A part left out is not touched. The status stays."""
    institute = Institute.objects.select_for_update().get(pk=institute.pk)
    changed = _changed(institute, profile)
    names = list(changed)
    if changed:
        institute = institute_services.update_profile(institute, **changed)
    if contact is not None:
        names += _save_contact(institute, contact)
    if main_location is not None:
        names += _save_main_location(institute, main_location)
    if ceo is not None:
        names += _save_ceo(institute, ceo)
    if social_links is not None:
        names += _save_social_links(institute, social_links)
    if names:
        _profile_edited(institute, names, by=by)
    return institute


@transaction.atomic
def set_institute_images(institute, *, by, logo=None, cover_img=None, ceo_photo=None):
    institute = Institute.objects.select_for_update().get(pk=institute.pk)
    names = []
    if logo:
        institute = institute_services.update_profile(institute, logo=logo)
        names.append("logo")
    if cover_img:
        institute = institute_services.set_cover_img(institute, cover_img)
        names.append("cover image")
    if ceo_photo:
        if not InstituteCEO.objects.filter(institute=institute).exists():
            raise ValidationError({"ceo_photo": "Save the CEO's name first."})
        institute_services.save_ceo(institute, photo=ceo_photo)
        names.append("CEO photo")
    _profile_edited(institute, names, by=by)
    return institute


@transaction.atomic
def add_gallery_image(institute, *, by, **fields):
    image = institute_services.add_gallery_image(institute, **fields)
    _profile_edited(institute, ["gallery photo added"], by=by)
    return image


@transaction.atomic
def update_gallery_image(image, *, by, **fields):
    for name, value in fields.items():
        setattr(image, name, value)
    image.save(update_fields=[*fields, "modified_at"])
    _profile_edited(image.institute, ["gallery photo changed"], by=by)
    return image


@transaction.atomic
def delete_gallery_image(image, *, by):
    image.delete()
    _profile_edited(image.institute, ["gallery photo removed"], by=by)


@transaction.atomic
def reorder_gallery(institute, ids, *, by):
    institute_services.reorder_gallery(institute, ids)
    _profile_edited(institute, ["gallery order"], by=by)


@transaction.atomic
def upload_document(institute, *, by, name, file):
    document = institute_services.add_document(
        institute, name=name, file=file, uploaded_by=by
    )
    _document_uploaded(document, AdminAction.DOCUMENT_UPLOADED, by=by)
    return document


@transaction.atomic
def replace_document(document, *, by, file):
    document = institute_services.reupload_document(document, file=file, uploaded_by=by)
    _document_uploaded(document, AdminAction.DOCUMENT_REPLACED, by=by)
    return document


def _document_uploaded(document, action, *, by):
    institute = document.institute
    _log(institute, action, by=by, detail=document.name)
    notification_services.notify(
        EventType.DOCUMENT_UPLOADED_BY_ADMIN,
        recipients=institute_services.staff_users(institute, permission="profile.view"),
        payload={
            "institute_name": institute.name,
            "institute_slug": institute.slug,
            "document_name": document.name,
        },
    )


# trainings
@transaction.atomic
def add_training(institute, *, by, **data):
    """A DRAFT. `publish_training` puts it live, after its cover image is uploaded."""
    training = training_services.create_training(institute, created_by=by, **data)
    _log(institute, AdminAction.TRAINING_ADDED, by=by, detail=training.title)
    return training


@transaction.atomic
def edit_training(training, *, by, **data):
    training = training_services.update_training(training, by_admin=True, **data)
    _log(training.institute, AdminAction.TRAINING_EDITED, by=by, detail=training.title)
    # a draft an admin is still writing is not news; publishing it is
    if training.created_by_id is None or training.status != TrainingStatus.DRAFT:
        notification_services.notify(
            EventType.TRAINING_EDITED_BY_ADMIN,
            recipients=institute_services.staff_users(
                training.institute, permission="trainings.view"
            ),
            payload={
                "training_title": training.title,
                "training_slug": training.slug,
            },
        )
    return training


@transaction.atomic
def set_training_cover(training, image, *, by):
    training = training_services.set_cover(training, image, by_admin=True)
    _log(
        training.institute,
        AdminAction.TRAINING_EDITED,
        by=by,
        detail=f"{training.title}: cover image",
    )
    return training


@transaction.atomic
def publish_training(training, *, by):
    training = training_services.publish(training, by=by)
    _log(
        training.institute, AdminAction.TRAINING_PUBLISHED, by=by, detail=training.title
    )
    return training


@transaction.atomic
def submit_training(training, *, by):
    training = training_services.submit(training, by=by)
    _log(
        training.institute, AdminAction.TRAINING_SUBMITTED, by=by, detail=training.title
    )
    return training
