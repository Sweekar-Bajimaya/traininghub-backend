from unittest import mock

from rest_framework.test import APITestCase

from apps.institutes import services as institute_services
from apps.institutes.constants import DocumentStatus, InstituteStatus
from apps.institutes.models import InstituteAdminLog, InstituteContact
from apps.institutes.tests.helpers import count_queries, next_pan_vat_number, pdf
from apps.notification.models import Notification
from apps.training.constants import TrainingStatus
from apps.training.models import Training
from apps.training.tests.helpers import (
    TempMediaMixin,
    approved_institute,
    make_admin,
    make_category,
    make_municipality,
    make_training,
    png,
    training_payload,
)

ADMIN = "/api/v1/admin/"


class OnBehalfTestCase(TempMediaMixin, APITestCase):
    def setUp(self):
        super().setUp()
        # no email task reaches the broker
        patcher = mock.patch("apps.notification.services.async_task")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.institute, self.owner, self.location = approved_institute()
        InstituteContact.objects.create(
            institute=self.institute,
            contact_person="Old Name",
            contact_phone="9811111111",
            contact_email="old@example.com",
        )
        self.admin = make_admin(
            "admin@example.com", ("manage_institutes", "manage_trainings")
        )
        self.client.force_authenticate(self.admin)
        self.url = f"{ADMIN}institutes/{self.institute.slug}/"

    def received(self, event):
        return Notification.objects.filter(recipient=self.owner, type=event).count()

    def assert_admins_not_told(self):
        others = Notification.objects.filter(recipient=self.admin).exclude(
            type="admin.account_created"
        )
        self.assertFalse(others.exists())


class EditInstituteTests(OnBehalfTestCase):
    def patch(self, data):
        return self.client.patch(self.url, data, format="json")

    def test_saves_every_part_and_records_who_did_it(self):
        other = make_municipality(code=9, name="Other")
        res = self.patch(
            {
                "name": "New Name",
                "registration_number": "REG-1",
                "contact": {
                    "contact_person": "New Person",
                    "website": "https://a.example",
                },
                "main_location": {"location": other.pk, "address": "New Road"},
                "ceo": {"name": "Boss", "message": "Hello"},
                "social_links": [
                    {"platform": "facebook", "url": "https://facebook.com/a"},
                    {
                        "platform": "other",
                        "label": "TikTok",
                        "url": "https://tiktok.com/@a",
                    },
                ],
            }
        )
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["name"], "New Name")
        self.assertEqual(res.data["contact"]["contact_person"], "New Person")
        self.assertEqual(res.data["contact"]["contact_phone"], "9811111111")
        self.assertEqual(res.data["contact"]["website"], "https://a.example")
        self.assertEqual(len(res.data["locations"]), 1)
        self.assertEqual(res.data["locations"][0]["address"], "New Road")
        self.assertEqual(res.data["ceo"]["name"], "Boss")
        self.assertEqual(len(res.data["social_links"]), 3)
        self.assertEqual(res.data["status"], InstituteStatus.APPROVED)
        log = InstituteAdminLog.objects.get()
        self.assertEqual(log.by, self.admin)
        self.assertIn("contact person", log.detail)
        activity = self.client.get(f"{self.url}activity/").data["results"]
        self.assertEqual(activity[0]["type"], "ADMIN_ACTION")
        self.assertEqual(activity[0]["by"], "Admin")

    def test_a_blank_url_removes_only_that_link(self):
        links = [
            {"platform": "other", "label": "TikTok", "url": "https://tiktok.com/@a"},
            {"platform": "other", "label": "WhatsApp", "url": "https://wa.me/977"},
        ]
        self.patch({"social_links": links})
        res = self.patch({"social_links": [{**links[0], "url": ""}]})
        self.assertEqual([l["label"] for l in res.data["social_links"]], ["WhatsApp"])

    def test_nothing_changed_records_nothing(self):
        res = self.patch(
            {"name": self.institute.name, "contact": {"contact_person": "Old Name"}}
        )
        self.assertEqual(res.status_code, 200)
        self.assertFalse(InstituteAdminLog.objects.exists())

    def test_staff_are_told_once_a_day(self):
        self.patch({"name": "One"})
        self.patch({"name": "Two"})
        self.assertEqual(self.received("institute.edited_by_admin"), 1)
        self.assertEqual(InstituteAdminLog.objects.count(), 2)

    def test_one_bad_part_saves_nothing(self):
        # the empty CEO name is only found by the service, after the name was written
        res = self.patch({"name": "New Name", "ceo": {"message": "No name"}})
        self.assertEqual(res.status_code, 400)
        self.institute.refresh_from_db()
        self.assertEqual(self.institute.name, "Alpha Institute")

    def test_refuses_bad_values(self):
        taken = next_pan_vat_number()
        approved_institute("Beta", "beta@example.com", code=2)[0]
        institute_services.Institute.objects.filter(name="Beta").update(
            pan_vat_number=taken
        )
        for data in (
            {"pan_vat_number": taken},
            {"pan_vat_number": "12"},
            {"social_links": [{"platform": "website", "url": "https://a.example"}]},
            {"social_links": [{"platform": "other", "url": "https://a.example"}]},
        ):
            with self.subTest(data=data):
                self.assertEqual(self.patch(data).status_code, 400)

    def test_needs_the_permission(self):
        for user, expected in (
            (None, 401),
            (self.owner, 403),
            (make_admin("t@example.com", ("manage_trainings",)), 403),
        ):
            self.client.force_authenticate(user)
            for method, path in (
                ("patch", ""),
                ("patch", "images/"),
                ("post", "resubmit/"),
                ("post", "documents/"),
                ("post", "gallery/"),
            ):
                with self.subTest(user=user, path=path):
                    res = getattr(self.client, method)(f"{self.url}{path}")
                    self.assertEqual(res.status_code, expected)

    def test_images(self):
        url = f"{self.url}images/"
        res = self.client.patch(url, {"ceo_photo": png()}, format="multipart")
        self.assertEqual(res.status_code, 400)  # no CEO yet
        self.assertEqual(
            self.client.patch(url, {}, format="multipart").status_code, 400
        )
        self.patch({"ceo": {"name": "Boss"}})
        res = self.client.patch(
            url,
            {
                "logo": png("l.png"),
                "cover_img": png("c.png"),
                "ceo_photo": png("p.png"),
            },
            format="multipart",
        )
        self.assertEqual(res.status_code, 200, res.data)
        self.assertTrue(
            res.data["logo"] and res.data["cover_img"] and res.data["ceo"]["photo"]
        )

    def test_gallery(self):
        url = f"{self.url}gallery/"
        ids = [
            self.client.post(
                url, {"image": png(), "caption": c}, format="multipart"
            ).data["id"]
            for c in ("a", "b")
        ]
        res = self.client.patch(f"{url}{ids[0]}/", {"caption": "z"}, format="json")
        self.assertEqual(res.data["caption"], "z")
        res = self.client.post(f"{url}reorder/", {"ids": ids[::-1]}, format="json")
        self.assertEqual([i["id"] for i in res.data], ids[::-1])
        self.assertEqual(self.client.delete(f"{url}{ids[0]}/").status_code, 204)
        self.assertEqual(
            [i["id"] for i in self.client.get(self.url).data["gallery"]], [ids[1]]
        )
        other = approved_institute("Beta", "beta@example.com", code=2)[0]
        wrong = f"{ADMIN}institutes/{other.slug}/gallery/{ids[1]}/"
        self.assertEqual(self.client.delete(wrong).status_code, 404)

    def test_resubmit_does_not_tell_the_admins(self):
        institute_services.Institute.objects.filter(pk=self.institute.pk).update(
            status=InstituteStatus.INFO_REQUESTED
        )
        self.assertEqual(
            self.client.get(self.url).data["available_actions"], ["resubmit"]
        )
        res = self.client.post(f"{self.url}resubmit/")
        self.assertEqual(res.data["status"], InstituteStatus.PENDING)
        self.assert_admins_not_told()


class DocumentTests(OnBehalfTestCase):
    def upload(self, **data):
        return self.client.post(
            f"{self.url}documents/",
            {"name": "PAN", "file": pdf(), **data},
            format="multipart",
        )

    def test_an_upload_is_verified_at_once(self):
        res = self.upload()
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual(res.data["status"], DocumentStatus.VERIFIED)
        self.assertEqual(res.data["uploaded_by"], "Admin")
        self.assertNotIn("file", res.data)
        self.assertEqual(self.received("document.uploaded_by_admin"), 1)
        self.assertEqual(self.upload().status_code, 400)  # the name is taken

    def test_the_detail_page_costs_the_same_with_more_documents(self):
        self.upload()
        one = count_queries(lambda: self.client.get(self.url))
        self.upload(name="Two")
        self.upload(name="Three")
        self.assertEqual(count_queries(lambda: self.client.get(self.url)), one)

    def test_only_a_rejected_document_is_replaced(self):
        document = institute_services.add_document(
            self.institute, name="Tax", file=pdf()
        )
        url = f"{self.url}documents/{document.pk}/file/"
        self.assertEqual(
            self.client.patch(url, {"file": pdf()}, format="multipart").status_code, 400
        )
        institute_services.review_document(
            document, status=DocumentStatus.REJECTED, by=self.admin, reason="Blurred"
        )
        res = self.client.patch(url, {"file": pdf("new.pdf")}, format="multipart")
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual((res.data["status"], res.data["reason"]), ("VERIFIED", ""))
        self.assert_admins_not_told()


class TrainingTests(OnBehalfTestCase):
    def setUp(self):
        super().setUp()
        self.category = make_category()

    def add(self, **overrides):
        data = training_payload(
            self.category, institute=self.institute.slug, **overrides
        )
        return self.client.post(f"{ADMIN}trainings/", data, format="json")

    def url_of(self, slug, action):
        return f"{ADMIN}trainings/{slug}/{action}/"

    def test_add_cover_publish(self):
        res = self.add()
        self.assertEqual(res.status_code, 201, res.data)
        self.assertEqual((res.data["status"], res.data["added_by"]), ("DRAFT", "Admin"))
        slug = res.data["slug"]
        res = self.client.post(
            self.url_of(slug, "cover"), {"cover_image": png()}, format="multipart"
        )
        self.assertEqual(res.status_code, 200, res.data)
        res = self.client.post(self.url_of(slug, "publish"))
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["status"], TrainingStatus.APPROVED)
        self.assertIsNotNone(res.data["published_at"])
        self.assertEqual(self.client.get(f"/api/v1/trainings/{slug}/").status_code, 200)
        self.assertEqual(self.received("training.added_by_admin"), 1)
        self.assertEqual(self.received("training.submitted"), 0)
        self.assert_admins_not_told()

    def test_an_incomplete_draft_is_not_published(self):
        slug = self.add(sessions=[]).data["slug"]
        res = self.client.post(self.url_of(slug, "publish"))
        self.assertEqual(res.status_code, 400)
        self.assertEqual(Training.objects.get(slug=slug).status, TrainingStatus.DRAFT)

    def test_the_institutes_own_draft_is_not_published_directly(self):
        training = make_training(self.institute, status=TrainingStatus.DRAFT)
        self.assertEqual(
            self.client.post(self.url_of(training.slug, "publish")).status_code, 400
        )
        res = self.client.post(self.url_of(training.slug, "submit"))
        self.assertEqual(res.data["status"], TrainingStatus.SUBMITTED)

    def test_only_an_approved_institute_and_it_never_changes(self):
        pending = approved_institute("Beta", "beta@example.com", code=2)[0]
        slug = self.add().data["slug"]
        self.client.patch(
            self.url_of(slug, "content"), {"institute": pending.slug}, format="json"
        )
        self.assertEqual(Training.objects.get(slug=slug).institute, self.institute)
        type(pending).objects.filter(pk=pending.pk).update(
            status=InstituteStatus.PENDING
        )
        data = training_payload(self.category, institute=pending.slug)
        res = self.client.post(f"{ADMIN}trainings/", data, format="json")
        self.assertEqual(res.status_code, 400)

    def test_content_round_trip(self):
        slug = self.add().data["slug"]
        form = self.client.get(self.url_of(slug, "content")).data
        self.assertEqual(form["institute"], self.institute.slug)
        self.assertEqual(form["category"], (self.category.parent or self.category).slug)
        res = self.client.patch(
            self.url_of(slug, "content"), {"title": "X"}, format="json"
        )
        self.assertEqual((res.status_code, res.data["title"]), (200, "X"))

    def test_a_live_training_goes_back_to_review(self):
        training = make_training(self.institute)
        url = self.url_of(training.slug, "content")
        res = self.client.patch(url, {"title": "Changed"}, format="json")
        self.assertEqual(res.data["status"], TrainingStatus.SUBMITTED)
        # the image can still change while it waits, and so can the text
        res = self.client.post(
            self.url_of(training.slug, "cover"),
            {"cover_image": png()},
            format="multipart",
        )
        self.assertEqual(res.status_code, 200)
        res = self.client.patch(url, {"title": "Again"}, format="json")
        self.assertEqual((res.status_code, res.data["status"]), (200, "SUBMITTED"))
        self.assertEqual(
            self.client.patch(url, {"sessions": []}, format="json").status_code, 400
        )

    def test_the_institute_still_cannot_edit_a_submitted_training(self):
        training = make_training(self.institute, status=TrainingStatus.SUBMITTED)
        self.client.force_authenticate(self.owner)
        res = self.client.patch(
            f"/api/v1/institute/trainings/{training.slug}/",
            {"title": "X"},
            format="json",
        )
        self.assertEqual(res.status_code, 400)

    def test_needs_the_permission(self):
        training = make_training(self.institute, status=TrainingStatus.DRAFT)
        self.client.force_authenticate(
            make_admin("i@example.com", ("manage_institutes",))
        )
        self.assertEqual(self.client.post(f"{ADMIN}trainings/").status_code, 403)
        for action in ("publish", "submit", "cover"):
            self.assertEqual(
                self.client.post(self.url_of(training.slug, action)).status_code, 403
            )
