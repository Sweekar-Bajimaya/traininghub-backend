import hashlib
from datetime import timedelta
from unittest import mock

from django.core import mail
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import RefreshToken

from apps.common.exceptions import TooManyRequests
from apps.common.models.location import Location
from apps.institutes import services, tasks
from apps.institutes.constants import (
    DocumentStatus,
    InstituteStatus,
    InvitationStatus,
    MemberRole,
)
from apps.institutes.models import (
    Institute,
    InstituteDocument,
    InstituteGalleryImage,
    InstituteInvitation,
    InstituteLocation,
    InstituteMember,
)
from apps.institutes.tests.helpers import (
    OWNER_EMAIL,
    PAN_VAT_NUMBER,
    PASSWORD,
    TempMediaMixin,
    User,
    add_location,
    issue_registration_otp,
    make_institute,
    make_municipality,
    pdf,
    reset_otps,
)
from apps.users import services as user_services
from apps.users.constants import OTPPurpose, Role


class WorkflowTests(TempMediaMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.institute, self.owner = make_institute()
        self.admin = User.objects.create_user(
            "admin@example.com", PASSWORD, role=Role.ADMIN
        )

    def test_every_pair_of_statuses(self):
        for start, allowed in InstituteStatus.TRANSITIONS.items():
            for target in InstituteStatus.TRANSITIONS:
                with self.subTest(start=start, target=target):
                    Institute.objects.filter(pk=self.institute.pk).update(status=start)
                    if target in allowed:
                        result = services._transition(
                            self.institute, target, reason="because"
                        )
                        self.assertEqual(result.status, target)
                    else:
                        with self.assertRaises(ValidationError):
                            services._transition(
                                self.institute, target, reason="because"
                            )

    def test_reason_is_required_to_reject_request_info_and_suspend(self):
        for service, status in (
            (services.reject, InstituteStatus.PENDING),
            (services.request_info, InstituteStatus.PENDING),
            (services.suspend, InstituteStatus.APPROVED),
        ):
            with self.subTest(service=service.__name__):
                Institute.objects.filter(pk=self.institute.pk).update(status=status)
                with self.assertRaises(ValidationError):
                    service(self.institute, by=self.admin, reason="  ")

    def test_reason_is_stored(self):
        result = services.reject(self.institute, by=self.admin, reason="Unclear scan")
        self.assertEqual(result.status_reason, "Unclear scan")

    def test_approval_needs_a_location_and_a_document(self):
        with self.assertRaises(ValidationError):
            services.approve(self.institute, by=self.admin)
        add_location(self.institute, make_municipality(), is_main=True)
        with self.assertRaises(ValidationError):
            services.approve(self.institute, by=self.admin)
        services.add_document(self.institute, name="License", file=pdf())
        self.assertEqual(
            services.approve(self.institute, by=self.admin).status,
            InstituteStatus.APPROVED,
        )

    def test_a_retired_location_does_not_count_for_approval(self):
        add_location(self.institute, make_municipality(), is_active=False)
        services.add_document(self.institute, name="License", file=pdf())
        with self.assertRaises(ValidationError):
            services.approve(self.institute, by=self.admin)

    def test_rejected_institute_can_re_apply(self):
        services.reject(self.institute, by=self.admin, reason="Unclear documents")
        self.assertEqual(
            services.resubmit(self.institute).status, InstituteStatus.PENDING
        )

    def test_info_request_can_be_answered(self):
        services.request_info(self.institute, by=self.admin, reason="Need the PAN")
        self.assertEqual(
            services.resubmit(self.institute).status, InstituteStatus.PENDING
        )

    def test_an_approved_institute_cannot_resubmit(self):
        Institute.objects.filter(pk=self.institute.pk).update(
            status=InstituteStatus.APPROVED
        )
        with self.assertRaises(ValidationError):
            services.resubmit(self.institute)

    def test_suspend_and_reinstate(self):
        Institute.objects.filter(pk=self.institute.pk).update(
            status=InstituteStatus.APPROVED
        )
        services.suspend(self.institute, by=self.admin, reason="Complaint")
        self.assertEqual(
            services.reinstate(self.institute, by=self.admin).status,
            InstituteStatus.APPROVED,
        )

    def test_suspended_staff_keep_their_accounts(self):
        Institute.objects.filter(pk=self.institute.pk).update(
            status=InstituteStatus.APPROVED
        )
        services.suspend(self.institute, by=self.admin, reason="Complaint")
        self.owner.refresh_from_db()
        self.assertTrue(self.owner.is_active)


class RegistrationTests(TestCase):
    def setUp(self):
        reset_otps()
        self.municipality = make_municipality()
        self.owner = {
            "email": OWNER_EMAIL,
            "password": PASSWORD,
        }
        self.contact = {
            "contact_person": "Contact",
            "contact_phone": "9811111111",
            "contact_email": "contact@example.com",
        }
        self.data = {
            "name": "New Institute",
            "type": "COMPANY",
            "pan_vat_number": PAN_VAT_NUMBER,
        }
        self.otp = issue_registration_otp(OWNER_EMAIL)

    def register(self, **kwargs):
        kwargs.setdefault("institute_data", self.data)
        kwargs.setdefault("owner", self.owner)
        kwargs.setdefault("contact", self.contact)
        kwargs.setdefault("otp", self.otp)
        kwargs.setdefault("locations", [{"location": self.municipality, "address": "A"}])
        return services.register(**kwargs)

    def code_is_alive(self):
        return (
            user_services.get_otp(OWNER_EMAIL, purpose=OTPPurpose.INSTITUTE_REGISTRATION)
            is not None
        )

    def test_creates_everything_with_the_first_location_as_main(self):
        institute = self.register(
            locations=[
                {"location": self.municipality, "address": "A"},
                {"location": self.municipality, "address": "B"},
            ],
        )
        self.assertEqual(institute.status, InstituteStatus.PENDING)
        self.assertEqual(institute.contact.contact_person, "Contact")
        member = institute.members.get()
        self.assertEqual(member.role, MemberRole.OWNER)
        self.assertEqual(member.user.role, Role.INSTITUTE_STAFF)
        self.assertTrue(member.user.check_password(PASSWORD))
        self.assertEqual(
            list(
                institute.locations.order_by("pk").values_list("is_main", flat=True)
            ),
            [True, False],
        )

    def test_a_failure_leaves_nothing_behind_and_keeps_the_code(self):
        with mock.patch.object(
            InstituteLocation.objects, "bulk_create", side_effect=RuntimeError("boom")
        ):
            with self.assertRaises(RuntimeError):
                self.register()
        self.assertFalse(Institute.objects.exists())
        self.assertFalse(User.objects.filter(email=OWNER_EMAIL).exists())
        self.assertTrue(self.code_is_alive())  # the user can fix the form and submit again

    def test_the_pan_vat_number_is_saved(self):
        self.assertEqual(self.register().pan_vat_number, PAN_VAT_NUMBER)

    def test_the_contact_telephone_number_is_saved(self):
        institute = self.register(
            contact={**self.contact, "telephone_number": "014123456"}
        )
        self.assertEqual(institute.contact.telephone_number, "014123456")

    def test_the_contact_telephone_number_is_optional(self):
        self.assertEqual(self.register().contact.telephone_number, "")

    def test_a_pan_vat_number_in_use_writes_nothing_and_keeps_the_code(self):
        make_institute(
            name="First", email="first@example.com", pan_vat_number=PAN_VAT_NUMBER
        )
        with self.assertRaises(IntegrityError):
            self.register()
        self.assertEqual(Institute.objects.count(), 1)
        self.assertFalse(User.objects.filter(email=OWNER_EMAIL).exists())
        self.assertTrue(self.code_is_alive())

    def test_a_province_is_not_a_valid_location(self):
        province = Location.objects.get(level="PROVINCE")
        with self.assertRaises(ValidationError):
            self.register(locations=[{"location": province, "address": "A"}])
        self.assertFalse(Institute.objects.exists())
        self.assertTrue(self.code_is_alive())

    def test_the_code_is_used_up_by_a_successful_registration(self):
        self.register()
        self.assertFalse(self.code_is_alive())
        with self.assertRaises(ValidationError):
            user_services.verify_otp(
                OWNER_EMAIL, self.otp, purpose=OTPPurpose.INSTITUTE_REGISTRATION
            )

    def test_a_wrong_code_writes_nothing(self):
        wrong = "000000" if self.otp != "000000" else "111111"
        with self.assertRaises(ValidationError) as caught:
            self.register(otp=wrong)
        self.assertIn("otp", caught.exception.message_dict)
        self.assertFalse(Institute.objects.exists())
        self.assertFalse(User.objects.exists())
        self.assertTrue(self.code_is_alive())

    def test_the_owner_email_is_matched_ignoring_case(self):
        # the code was sent to the lower-case address; the form is submitted in another case
        self.register(owner={**self.owner, "email": "OWNER@Example.com"})
        self.assertTrue(User.objects.filter(email__iexact=OWNER_EMAIL).exists())
        self.assertFalse(self.code_is_alive())

    def test_a_parallel_request_that_lost_the_race_for_the_code_is_rolled_back(self):
        # both requests passed the check; the other one used the code up first
        real = user_services.consume_otp

        def other_request_wins(email, *, purpose):
            real(email, purpose=purpose)
            real(email, purpose=purpose)  # ours: the code is already gone

        with mock.patch("apps.institutes.services.user_services.consume_otp", other_request_wins):
            with self.assertRaises(ValidationError):
                self.register()
        self.assertFalse(Institute.objects.exists())
        self.assertFalse(User.objects.filter(email=OWNER_EMAIL).exists())


class RegistrationOtpServiceTests(TestCase):
    def setUp(self):
        reset_otps()

    def test_an_address_with_an_account_gets_no_code_but_burns_the_cooldown(self):
        User.objects.create_user(OWNER_EMAIL, PASSWORD)
        with mock.patch("apps.users.services.async_task") as queued:
            with self.assertRaises(ValidationError):
                user_services.send_registration_otp(OWNER_EMAIL)
            with self.assertRaises(TooManyRequests):  # the cooldown was claimed first
                user_services.send_registration_otp(OWNER_EMAIL)
        queued.assert_not_called()

    def test_codes_are_six_digits_and_may_start_with_zero(self):
        with mock.patch("apps.users.services.secrets.randbelow", return_value=42):
            code = issue_registration_otp(OWNER_EMAIL)
        self.assertEqual(code, "000042")


class LocationTests(TestCase):
    def setUp(self):
        self.institute, _ = make_institute()
        self.municipality = make_municipality()

    def test_the_first_active_location_becomes_main(self):
        first = services.add_location(
            self.institute, location=self.municipality, address="A"
        )
        second = services.add_location(
            self.institute, location=self.municipality, address="B"
        )
        self.assertTrue(first.is_main)
        self.assertFalse(second.is_main)

    def test_a_district_cannot_be_used(self):
        district = Location.objects.get(level="DISTRICT")
        with self.assertRaises(ValidationError):
            services.add_location(self.institute, location=district, address="A")

    def test_a_retired_municipality_cannot_be_used(self):
        Location.objects.filter(pk=self.municipality.pk).update(is_active=False)
        self.municipality.refresh_from_db()
        with self.assertRaises(ValidationError):
            services.add_location(
                self.institute, location=self.municipality, address="A"
            )

    def test_set_main_moves_the_main_office(self):
        first = services.add_location(
            self.institute, location=self.municipality, address="A"
        )
        second = services.add_location(
            self.institute, location=self.municipality, address="B"
        )
        services.set_main_location(second)
        first.refresh_from_db()
        second.refresh_from_db()
        self.assertFalse(first.is_main)
        self.assertTrue(second.is_main)
        self.assertEqual(self.institute.locations.filter(is_main=True).count(), 1)

    def test_an_inactive_location_cannot_become_main(self):
        add_location(self.institute, self.municipality, is_main=True)
        inactive = add_location(self.institute, self.municipality, is_active=False)
        with self.assertRaises(ValidationError):
            services.set_main_location(inactive)

    def test_the_main_office_cannot_be_deactivated(self):
        main = services.add_location(
            self.institute, location=self.municipality, address="A"
        )
        with self.assertRaises(ValidationError):
            services.deactivate_location(main)

    def test_a_branch_can_be_deactivated(self):
        services.add_location(self.institute, location=self.municipality, address="A")
        branch = services.add_location(
            self.institute, location=self.municipality, address="B"
        )
        self.assertFalse(services.deactivate_location(branch).is_active)

    def test_update_changes_the_address(self):
        location = services.add_location(
            self.institute, location=self.municipality, address="Old"
        )
        updated = services.update_location(location, address="New")
        self.assertEqual(updated.address, "New")


class DocumentAndGalleryTests(TempMediaMixin, TestCase):
    def setUp(self):
        super().setUp()
        self.institute, _ = make_institute()
        self.admin = User.objects.create_user(
            "admin@example.com", PASSWORD, role=Role.ADMIN
        )

    def png(self, name="a.png"):
        return SimpleUploadedFile(name, b"not-really-a-png", content_type="image/png")

    def test_document_review(self):
        document = services.add_document(self.institute, name="License", file=pdf())
        self.assertEqual(document.status, DocumentStatus.PENDING)
        reviewed = services.review_document(
            document, status=DocumentStatus.VERIFIED, by=self.admin
        )
        self.assertEqual(reviewed.status, DocumentStatus.VERIFIED)

    def test_document_review_refuses_other_statuses(self):
        document = services.add_document(self.institute, name="License", file=pdf())
        with self.assertRaises(ValidationError):
            services.review_document(
                document, status=DocumentStatus.PENDING, by=self.admin
            )

    def reject(self, document):
        return services.review_document(
            document, status=DocumentStatus.REJECTED, by=self.admin
        )

    def test_uploading_a_rejected_document_again_reuses_its_row(self):
        document = services.add_document(self.institute, name="PAN/VAT", file=pdf())
        self.reject(document)
        again = services.reupload_document(
            document, file=SimpleUploadedFile("new.pdf", b"%PDF-1.4 second")
        )
        self.assertEqual(again.pk, document.pk)
        self.assertEqual(again.name, "PAN/VAT")
        self.assertEqual(again.status, DocumentStatus.RE_UPLOADED)
        self.assertEqual(self.institute.documents.count(), 1)
        with again.file.open("rb") as stored:
            self.assertEqual(stored.read(), b"%PDF-1.4 second")

    def test_the_rejected_file_is_deleted_once_the_upload_commits(self):
        document = services.add_document(self.institute, name="PAN/VAT", file=pdf())
        self.reject(document)
        old_name, storage = document.file.name, document.file.storage
        with self.captureOnCommitCallbacks(execute=True):
            services.reupload_document(document, file=pdf("new.pdf"))
        self.assertFalse(storage.exists(old_name))

    def test_a_document_that_is_not_rejected_cannot_be_uploaded_again(self):
        for status in (
            DocumentStatus.PENDING,
            DocumentStatus.VERIFIED,
            DocumentStatus.RE_UPLOADED,
        ):
            with self.subTest(status=status):
                document = services.add_document(
                    self.institute, name=f"Doc {status}", file=pdf()
                )
                self.institute.documents.filter(pk=document.pk).update(status=status)
                with self.assertRaises(ValidationError):
                    services.reupload_document(document, file=pdf("new.pdf"))
                document.refresh_from_db()
                self.assertEqual(document.status, status)
                with document.file.open("rb") as stored:
                    self.assertEqual(stored.read(), b"%PDF-1.4 test")  # the file is kept

    def test_adding_a_name_the_institute_already_has_is_refused_in_any_status(self):
        for status in DocumentStatus.CHOICES:
            status = status[0]
            with self.subTest(status=status):
                document = services.add_document(
                    self.institute, name=f"Doc {status}", file=pdf()
                )
                self.institute.documents.filter(pk=document.pk).update(status=status)
                with self.assertRaises(ValidationError) as caught:
                    services.add_document(
                        self.institute, name=f" doc {status}", file=pdf("new.pdf")
                    )
                self.assertIn("name", caught.exception.message_dict)
                self.assertEqual(
                    self.institute.documents.filter(name__iexact=document.name).count(),
                    1,
                )

    def test_two_institutes_can_each_have_a_document_of_the_same_name(self):
        other, _ = make_institute(name="Other", email="other@example.com")
        services.add_document(self.institute, name="PAN/VAT", file=pdf())
        services.add_document(other, name="PAN/VAT", file=pdf())
        self.assertEqual(InstituteDocument.objects.filter(name="PAN/VAT").count(), 2)

    def test_gallery_images_are_appended_in_order(self):
        positions = [
            services.add_gallery_image(self.institute, image=self.png(f"{i}.png")).position
            for i in range(3)
        ]
        self.assertEqual(positions, [0, 1, 2])

    def test_gallery_reorder(self):
        a, b, c = [
            services.add_gallery_image(self.institute, image=self.png(f"{i}.png"))
            for i in range(3)
        ]
        services.reorder_gallery(self.institute, [c.pk, a.pk, b.pk])
        ordered = list(
            InstituteGalleryImage.objects.filter(institute=self.institute)
            .order_by("position")
            .values_list("pk", flat=True)
        )
        self.assertEqual(ordered, [c.pk, a.pk, b.pk])

    def test_gallery_reorder_needs_every_id_exactly_once(self):
        a, b = [
            services.add_gallery_image(self.institute, image=self.png(f"{i}.png"))
            for i in range(2)
        ]
        for ids in ([a.pk], [a.pk, a.pk], [a.pk, b.pk, 999999]):
            with self.subTest(ids=ids):
                with self.assertRaises(ValidationError):
                    services.reorder_gallery(self.institute, ids)

    def test_gallery_reorder_ignores_other_institutes_images(self):
        other, _ = make_institute(name="Other", email="other@example.com")
        foreign = services.add_gallery_image(other, image=self.png("x.png"))
        mine = services.add_gallery_image(self.institute, image=self.png("y.png"))
        with self.assertRaises(ValidationError):
            services.reorder_gallery(self.institute, [mine.pk, foreign.pk])
