from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.common.models.category import Category
from apps.enquiries.constants import EnquiryStatus
from apps.enquiries.models import Enquiry
from apps.enquiries.tests.helpers import (
    approved_institute,
    count_queries,
    make_admin,
    make_category,
    make_enquiry,
    make_training,
)
from apps.institutes import services as institute_services
from apps.institutes.constants import DocumentStatus, InstituteStatus
from apps.institutes.models import Institute, InstituteDocument
from apps.institutes.tests.helpers import TempMediaMixin, make_institute, pdf
from apps.training.constants import TrainingStatus
from apps.training.models import Training
from apps.users.constants import Role

User = get_user_model()

PASSWORD = "Str0ng-pass-123!"
ROOT = "/api/v1/admin/"


class ControlPanelRoutesTests(APITestCase):
    """The admin endpoints themselves are tested with their own resource (users, common, institutes,
    training); this pins the routing the control panel adds on top."""

    def setUp(self):
        self.client.force_authenticate(
            User.objects.create_superuser("root@example.com", PASSWORD)
        )

    def test_root_lists_every_admin_group(self):
        response = self.client.get(ROOT)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.data),
            {"users/admins", "categories", "institutes", "trainings", "enquiries"},
        )

    def test_admins_live_under_the_control_panel(self):
        payload = {
            "email": "new.admin@example.com",
            "full_name": "New Admin",
            "password": PASSWORD,
            "permissions": ["manage_enquiries"],
        }
        response = self.client.post(f"{ROOT}users/admins/", payload, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(
            User.objects.get(email=payload["email"]).role, Role.ADMIN
        )
        self.assertEqual(self.client.get(f"{ROOT}users/admins/").status_code, 200)

    def test_the_old_admins_path_is_gone(self):
        self.assertEqual(self.client.get("/api/v1/user/admins/").status_code, 404)


class AdminEnquiryTests(APITestCase):
    """`admin/enquiries/`: a read-only monitor of every institute's enquiries, behind
    `users.manage_enquiries`."""

    URL = ROOT + "enquiries/"
    SUMMARY_URL = URL + "summary/"

    def setUp(self):
        self.institute, _, _ = approved_institute()
        self.training = make_training(self.institute)  # Python, under Technology
        make_enquiry(self.training)
        make_enquiry(self.training, status=EnquiryStatus.CONVERTED)
        self.monitor = make_admin("monitor@example.com", permissions=("manage_enquiries",))
        self.client.force_authenticate(self.monitor)

    def second_institute_enquiry(self, **overrides):
        """An enquiry of another institute, for a training under a top-level category used directly."""
        institute, _, _ = approved_institute("Beta Institute", "beta@example.com", code=2)
        design = Category.objects.create(name="Design")
        training = make_training(institute, category=design, title="Logo design")
        return make_enquiry(training, **overrides)

    def test_access(self):
        reviewer = make_admin("reviewer@example.com")  # manage_trainings only
        root = User.objects.create_superuser("root@example.com", PASSWORD)
        cases = ((None, 401), (reviewer, 403), (self.monitor, 200), (root, 200))
        for url in (self.URL, self.SUMMARY_URL):
            for user, expected in cases:
                with self.subTest(url=url, user=getattr(user, "email", "anonymous")):
                    self.client.force_authenticate(user)
                    self.assertEqual(self.client.get(url).status_code, expected)

    def test_a_row_shows_the_institute_and_the_parent_category(self):
        row = self.client.get(self.URL).data["results"][0]
        self.assertEqual(
            set(row),
            {
                "id", "name", "type", "status", "training_title",
                "institute_name", "category", "created_at",
            },
        )
        self.assertEqual(row["institute_name"], self.institute.name)
        self.assertEqual(row["training_title"], self.training.title)
        self.assertEqual(row["category"], "Technology")

    def test_a_top_level_category_shows_itself(self):
        self.second_institute_enquiry()
        row = next(
            r for r in self.client.get(self.URL).data["results"]
            if r["institute_name"] == "Beta Institute"
        )
        self.assertEqual(row["category"], "Design")

    def test_every_institutes_enquiries_are_listed_newest_first(self):
        newest = self.second_institute_enquiry()
        res = self.client.get(self.URL)
        self.assertEqual(res.data["count"], 3)
        self.assertEqual(res.data["results"][0]["id"], newest.pk)

    def test_nothing_can_be_written(self):
        row = self.client.get(self.URL).data["results"][0]
        for method in (self.client.post, self.client.put, self.client.patch, self.client.delete):
            for url in (self.URL, self.SUMMARY_URL):
                with self.subTest(method=method.__name__, url=url):
                    self.assertEqual(method(url).status_code, 405)
        self.assertEqual(self.client.get(f"{self.URL}{row['id']}/").status_code, 404)

    def test_filter_by_status_and_institute(self):
        self.second_institute_enquiry()
        res = self.client.get(self.URL, {"status": EnquiryStatus.CONVERTED})
        self.assertEqual([r["status"] for r in res.data["results"]], [EnquiryStatus.CONVERTED])
        res = self.client.get(self.URL, {"institute": self.institute.slug})
        self.assertEqual(res.data["count"], 2)
        res = self.client.get(self.URL, {"institute": "no-such-institute"})
        self.assertEqual(res.data["count"], 0)

    def test_filter_by_the_top_level_category(self):
        self.second_institute_enquiry()
        technology = self.training.category.parent.slug  # the training sits in its sub-category
        res = self.client.get(self.URL, {"category": technology})
        self.assertEqual(res.status_code, 200)
        self.assertEqual({r["category"] for r in res.data["results"]}, {"Technology"})
        self.assertEqual(res.data["count"], 2)
        res = self.client.get(self.URL, {"category": Category.objects.get(name="Design").slug})
        self.assertEqual([r["category"] for r in res.data["results"]], ["Design"])

    def test_search_matches_the_visitor_the_training_and_the_institute(self):
        self.second_institute_enquiry(name="Sita Rai")
        for term, expected in (("sita", 1), ("logo", 1), ("beta", 1), ("python", 2), ("zzz", 0)):
            with self.subTest(term=term):
                res = self.client.get(self.URL, {"search": term})
                self.assertEqual(res.data["count"], expected)

    def test_summary_counts_total_and_converted(self):
        self.assertEqual(self.client.get(self.SUMMARY_URL).data, {"total": 2, "converted": 1})
        self.second_institute_enquiry(status=EnquiryStatus.CONVERTED)
        self.assertEqual(self.client.get(self.SUMMARY_URL).data, {"total": 3, "converted": 2})

    def test_summary_follows_the_filters(self):
        self.second_institute_enquiry(status=EnquiryStatus.CONVERTED)
        res = self.client.get(self.SUMMARY_URL, {"institute": self.institute.slug})
        self.assertEqual(res.data, {"total": 2, "converted": 1})
        res = self.client.get(self.SUMMARY_URL, {"institute": "no-such-institute"})
        self.assertEqual(res.data, {"total": 0, "converted": 0})

    def test_the_list_query_count_does_not_grow_with_the_rows(self):
        self.client.get(self.URL)  # warm-up: the admin's permissions are cached on the user after it
        before = count_queries(lambda: self.client.get(self.URL))
        for _ in range(5):
            make_enquiry(self.training)
        self.assertEqual(count_queries(lambda: self.client.get(self.URL)), before)


class AdminDashboardSummaryTests(APITestCase):
    """`admin/dashboard/summary/`: the dashboard's cards in one call, a section per permission."""

    URL = ROOT + "dashboard/summary/"

    def setUp(self):
        # institutes: 5 in all, 1 PENDING (INFO_REQUESTED waits for the owner, so it is not counted), 2 APPROVED
        self.institute, _, _ = approved_institute()
        for number, status in enumerate(
            (
                InstituteStatus.APPROVED,
                InstituteStatus.PENDING,
                InstituteStatus.INFO_REQUESTED,
                InstituteStatus.REJECTED,
            )
        ):
            make_institute(f"Institute {number}", status, f"owner{number}@example.com")
        # trainings: 9 rows, the DRAFT is left out of the total (8); CHANGES_REQUESTED is not "rejected"
        self.category = make_category()
        self.trainings = {}
        for number, status in enumerate(
            (
                TrainingStatus.DRAFT,
                TrainingStatus.SUBMITTED,
                TrainingStatus.SUBMITTED,
                TrainingStatus.APPROVED,
                TrainingStatus.APPROVED,
                TrainingStatus.APPROVED,
                TrainingStatus.REJECTED,
                TrainingStatus.CHANGES_REQUESTED,
                TrainingStatus.UNPUBLISHED,
            )
        ):
            self.trainings[number] = make_training(
                self.institute, category=self.category, status=status, title=f"Course {number}"
            )
        # enquiries: 4 in all, 2 NEW, 1 CONVERTED
        training = self.trainings[3]
        make_enquiry(training)
        make_enquiry(training)
        make_enquiry(training, status=EnquiryStatus.CONTACTED)
        make_enquiry(training, status=EnquiryStatus.CONVERTED)
        self.root = User.objects.create_superuser("root@example.com", PASSWORD)
        self.client.force_authenticate(self.root)

    def test_every_section_for_a_super_admin(self):
        res = self.client.get(self.URL)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            res.data,
            {
                "institutes": {"total": 5, "pending": 1, "approved": 2},
                "trainings": {"total": 8, "pending_review": 2, "approved": 3, "rejected": 1},
                "enquiries": {"total": 4, "new": 2, "converted": 1},
            },
        )

    def test_an_empty_platform_reads_zero(self):
        Enquiry.objects.all().delete()
        Training.objects.all().delete()
        Institute.objects.all().delete()
        self.assertEqual(
            self.client.get(self.URL).data,
            {
                "institutes": {"total": 0, "pending": 0, "approved": 0},
                "trainings": {"total": 0, "pending_review": 0, "approved": 0, "rejected": 0},
                "enquiries": {"total": 0, "new": 0, "converted": 0},
            },
        )

    def test_access(self):
        owner = make_institute("Gamma", InstituteStatus.APPROVED, "gamma@example.com")[1]
        no_rights = make_admin("none@example.com", permissions=())
        cases = ((None, 401), (owner, 403), (no_rights, 403), (self.root, 200))
        for user, expected in cases:
            with self.subTest(user=getattr(user, "email", "anonymous")):
                self.client.force_authenticate(user)
                self.assertEqual(self.client.get(self.URL).status_code, expected)

    def test_a_section_needs_its_own_permission(self):
        cases = (
            (("manage_institutes",), {"institutes"}),
            (("manage_trainings",), {"trainings"}),
            (("manage_enquiries",), {"enquiries"}),
            (("manage_institutes", "manage_enquiries"), {"institutes", "enquiries"}),
        )
        for permissions, expected in cases:
            with self.subTest(permissions=permissions):
                admin = make_admin("admin@example.com", permissions=permissions)
                self.client.force_authenticate(admin)
                res = self.client.get(self.URL)
                self.assertEqual(res.status_code, 200)
                self.assertEqual(set(res.data), expected)
                admin.delete()

    def test_the_counts_ignore_filters(self):
        res = self.client.get(self.URL, {"status": "APPROVED", "institute": self.institute.slug})
        self.assertEqual(res.data["enquiries"]["total"], 4)
        self.assertEqual(res.data["institutes"]["total"], 5)

    def test_nothing_can_be_written(self):
        for method in (self.client.post, self.client.put, self.client.patch, self.client.delete):
            with self.subTest(method=method.__name__):
                self.assertEqual(method(self.URL).status_code, 405)

    def test_three_queries_however_many_rows(self):
        self.assertEqual(count_queries(lambda: self.client.get(self.URL)), 3)
        for _ in range(5):
            make_enquiry(self.trainings[3])
        self.assertEqual(count_queries(lambda: self.client.get(self.URL)), 3)


class AdminReviewQueueTests(TempMediaMixin, APITestCase):
    """`admin/dashboard/review-queue/`: what waits for an admin, newest first."""

    URL = ROOT + "dashboard/review-queue/"

    def setUp(self):
        super().setUp()
        self.root = User.objects.create_superuser("root@example.com", PASSWORD)
        self.client.force_authenticate(self.root)
        self.live, _, _ = approved_institute()  # owns the trainings
        self.category = make_category()
        self.counter = 0

    # helpers
    def institute(self, name, status=InstituteStatus.PENDING):
        self.counter += 1
        return make_institute(name, status, f"owner{self.counter}@example.com")

    def document(self, institute, status):
        self.counter += 1
        return InstituteDocument.objects.create(
            institute=institute,
            name=f"Document {self.counter}",
            status=status,
            file=pdf(f"d{self.counter}.pdf"),
        )

    def submitted(self, title, **fields):
        training = make_training(
            self.live, category=self.category, status=TrainingStatus.SUBMITTED, title=title
        )
        if fields:
            Training.objects.filter(pk=training.pk).update(**fields)
        return training

    def data(self, **params):
        res = self.client.get(self.URL, params)
        self.assertEqual(res.status_code, 200, res.data)
        return res.data

    def titles(self, **params):
        return [row["title"] for row in self.data(**params)["results"]]

    # what is in it
    def test_an_empty_platform(self):
        self.assertEqual(
            self.data(),
            {"total": 0, "counts": {"institutes": 0, "documents": 0, "trainings": 0}, "results": []},
        )

    def test_a_new_institute_shows_the_documents_waiting_for_review(self):
        institute, _ = self.institute("Glow Academy")
        self.document(institute, DocumentStatus.PENDING)
        self.document(institute, DocumentStatus.PENDING)
        self.document(institute, DocumentStatus.VERIFIED)  # not waiting
        (row,) = self.data()["results"]
        self.assertEqual(
            {key: row[key] for key in ("type", "reason", "slug", "title", "documents_count", "institute_name")},
            {
                "type": "INSTITUTE",
                "reason": "NEW",
                "slug": institute.slug,
                "title": "Glow Academy",
                "documents_count": 2,
                "institute_name": None,
            },
        )

    def test_an_institute_that_answered_an_info_request_is_resubmitted(self):
        institute, owner = self.institute("Koshi Institute", InstituteStatus.INFO_REQUESTED)
        self.document(institute, DocumentStatus.RE_UPLOADED)
        self.assertEqual(self.data()["total"], 0)  # waiting for the owner, not for an admin
        institute_services.resubmit(institute, by=owner)
        (row,) = self.data()["results"]
        self.assertEqual((row["reason"], row["documents_count"]), ("RESUBMITTED", 1))

    def test_a_resubmitted_institute_waits_since_its_resubmission(self):
        institute, owner = self.institute("Koshi Institute", InstituteStatus.INFO_REQUESTED)
        Institute.objects.filter(pk=institute.pk).update(created_at=timezone.now() - timedelta(days=30))
        newer, _ = self.institute("Newer Institute")
        Institute.objects.filter(pk=newer.pk).update(created_at=timezone.now() - timedelta(days=2))
        institute_services.resubmit(institute, by=owner)  # registered long ago, resubmitted just now
        self.assertEqual(self.titles(), ["Koshi Institute", "Newer Institute"])

    def test_rejected_and_info_requested_institutes_are_not_waiting_for_an_admin(self):
        for status in (InstituteStatus.REJECTED, InstituteStatus.INFO_REQUESTED, InstituteStatus.SUSPENDED):
            institute, _ = self.institute(f"{status} Institute", status)
            self.document(institute, DocumentStatus.RE_UPLOADED)
        self.assertEqual(self.data()["results"], [])

    def test_a_rejected_document_uploaded_again_by_an_approved_institute(self):
        institute, _ = self.institute("Approved Institute", InstituteStatus.APPROVED)
        self.document(institute, DocumentStatus.RE_UPLOADED)
        self.document(institute, DocumentStatus.RE_UPLOADED)
        (row,) = self.data()["results"]
        self.assertEqual(
            (row["type"], row["reason"], row["slug"], row["documents_count"]),
            ("INSTITUTE", "DOCUMENTS_REUPLOADED", institute.slug, 2),
        )
        self.assertEqual(self.data()["counts"]["documents"], 1)  # institutes, not documents

    def test_documents_that_were_never_rejected_do_not_count(self):
        # approving an institute does not verify its documents, so these are everywhere and are not requests
        institute, _ = self.institute("Approved Institute", InstituteStatus.APPROVED)
        self.document(institute, DocumentStatus.PENDING)
        self.document(institute, DocumentStatus.VERIFIED)
        self.document(institute, DocumentStatus.REJECTED)
        self.assertEqual(self.data()["total"], 0)

    def test_only_a_submitted_training_is_waiting(self):
        self.submitted("Waiting training")
        for status in (
            TrainingStatus.DRAFT,
            TrainingStatus.CHANGES_REQUESTED,
            TrainingStatus.REJECTED,
            TrainingStatus.APPROVED,
            TrainingStatus.UNPUBLISHED,
        ):
            make_training(self.live, category=self.category, status=status, title=f"{status} training")
        (row,) = self.data()["results"]
        self.assertEqual(
            {key: row[key] for key in ("type", "title", "institute_name", "documents_count")},
            {"type": "TRAINING", "title": "Waiting training", "institute_name": "Alpha Institute", "documents_count": None},
        )

    def test_why_a_training_is_waiting(self):
        self.submitted("First submit")
        self.submitted("After changes", review_feedback="Add a syllabus")
        self.submitted("Live one, edited", published_at=timezone.now())
        self.submitted("Both", review_feedback="Fix the fee", published_at=timezone.now())
        reasons = {row["title"]: row["reason"] for row in self.data(limit=20)["results"]}
        self.assertEqual(
            reasons,
            {
                "First submit": "NEW",
                "After changes": "RESUBMITTED",
                "Live one, edited": "EDITED",
                "Both": "RESUBMITTED",
            },
        )

    # order, limit, counts
    def test_newest_first_across_the_kinds(self):
        now = timezone.now()
        oldest, _ = self.institute("Oldest institute")
        Institute.objects.filter(pk=oldest.pk).update(created_at=now - timedelta(days=3))
        young, _ = self.institute("Younger institute")
        Institute.objects.filter(pk=young.pk).update(created_at=now - timedelta(hours=1))
        reuploaded, _ = self.institute("Re-uploaded institute", InstituteStatus.APPROVED)
        document = self.document(reuploaded, DocumentStatus.RE_UPLOADED)
        InstituteDocument.objects.filter(pk=document.pk).update(modified_at=now - timedelta(days=1))
        self.submitted("Training", modified_at=now)
        self.assertEqual(
            self.titles(), ["Training", "Younger institute", "Re-uploaded institute", "Oldest institute"]
        )

    def test_the_limit_cuts_the_list_not_the_counts(self):
        for number in range(4):
            self.institute(f"Institute {number}")
            self.submitted(f"Training {number}")
        data = self.data(limit=3)
        self.assertEqual(len(data["results"]), 3)
        self.assertEqual((data["counts"]["institutes"], data["counts"]["trainings"], data["total"]), (4, 4, 8))
        self.assertEqual(len(self.data()["results"]), 5)  # the default
        self.assertEqual(len(self.data(limit=20)["results"]), 8)

    def test_the_overall_top_is_correct_when_one_kind_has_many(self):
        now = timezone.now()
        for number in range(6):
            institute, _ = self.institute(f"Old institute {number}")
            Institute.objects.filter(pk=institute.pk).update(created_at=now - timedelta(days=10 + number))
        self.submitted("The only training", modified_at=now - timedelta(days=1))
        self.assertEqual(self.titles(limit=2), ["The only training", "Old institute 0"])

    def test_the_counts_are_the_dashboards_cards(self):
        self.institute("Pending one")
        self.institute("Pending two")
        self.institute("Waiting for the owner", InstituteStatus.INFO_REQUESTED)
        self.submitted("Submitted one")
        make_training(self.live, category=self.category, status=TrainingStatus.APPROVED, title="Live")
        cards = self.client.get(ROOT + "dashboard/summary/").data
        counts = self.data()["counts"]
        self.assertEqual(counts["institutes"], cards["institutes"]["pending"])
        self.assertEqual(counts["trainings"], cards["trainings"]["pending_review"])
        self.assertEqual((counts["institutes"], counts["trainings"]), (2, 1))

    # access
    def test_a_kind_per_permission(self):
        self.institute("Pending institute")
        reuploaded, _ = self.institute("Approved institute", InstituteStatus.APPROVED)
        self.document(reuploaded, DocumentStatus.RE_UPLOADED)
        self.submitted("Submitted training")
        cases = (
            (("manage_institutes",), {"institutes", "documents"}, {"INSTITUTE"}),
            (("manage_trainings",), {"trainings"}, {"TRAINING"}),
            (("manage_institutes", "manage_trainings"), {"institutes", "documents", "trainings"}, {"INSTITUTE", "TRAINING"}),
        )
        for permissions, kinds, types in cases:
            with self.subTest(permissions=permissions):
                admin = make_admin("admin@example.com", permissions=permissions)
                self.client.force_authenticate(admin)
                data = self.data(limit=20)
                self.assertEqual(set(data["counts"]), kinds)
                self.assertEqual({row["type"] for row in data["results"]}, types)
                self.assertEqual(data["total"], sum(data["counts"].values()))
                admin.delete()

    def test_who_may_read_it(self):
        other = make_admin("enquiries@example.com", permissions=("manage_enquiries",))
        for user, expected in ((None, 401), (other, 403), (self.root, 200)):
            with self.subTest(user=getattr(user, "email", "anonymous")):
                self.client.force_authenticate(user)
                self.assertEqual(self.client.get(self.URL).status_code, expected)

    def test_a_bad_limit_is_a_400(self):
        for limit in ("0", "21", "many", "-1"):
            with self.subTest(limit=limit):
                res = self.client.get(self.URL, {"limit": limit})
                self.assertEqual(res.status_code, 400)
                self.assertIn("limit", res.data)

    def test_nothing_can_be_written(self):
        for method in (self.client.post, self.client.put, self.client.patch, self.client.delete):
            with self.subTest(method=method.__name__):
                self.assertEqual(method(self.URL).status_code, 405)

    def test_the_queries_do_not_grow_with_the_rows(self):
        self.institute("First pending")
        one = count_queries(lambda: self.client.get(self.URL))
        for number in range(6):
            institute, _ = self.institute(f"Pending {number}")
            self.document(institute, DocumentStatus.PENDING)
            approved, _ = self.institute(f"Approved {number}", InstituteStatus.APPROVED)
            self.document(approved, DocumentStatus.RE_UPLOADED)
            self.submitted(f"Training {number}")
        self.assertEqual(count_queries(lambda: self.client.get(self.URL)), one)
