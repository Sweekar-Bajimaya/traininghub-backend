from django.contrib.auth import get_user_model
from django.db.models import (
    Case,
    Count,
    F,
    Func,
    IntegerField,
    OuterRef,
    Prefetch,
    Q,
    Subquery,
    Value,
    When,
)
from django.db.models.functions import Coalesce
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.generics import (
    CreateAPIView,
    GenericAPIView,
    ListAPIView,
    RetrieveAPIView,
    UpdateAPIView,
    get_object_or_404,
)
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.analytics import selectors as analytics_selectors
from apps.analytics.api.v1 import views as analytics_views
from apps.common.models.category import Category
from apps.common.viewsets import (
    CreateListRetrieveUpdateViewSet,
    CreateListUpdateDestroyViewSet,
    ListViewSet,
    ReadOnlyViewSet,
)
from apps.control_panel import services
from apps.control_panel.api.v1 import selectors
from apps.control_panel.api.v1.filters import (
    AdminCategoryFilter,
    AdminEnquiryFilter,
    AdminInstituteFilter,
    AdminTrainingFilter,
)
from apps.control_panel.api.v1.serializers import (
    AdminCategorySerializer,
    AdminDashboardSummarySerializer,
    AdminDocumentSerializer,
    AdminDocumentUploadSerializer,
    AdminEnquiryListSerializer,
    AdminGalleryImageSerializer,
    AdminInstituteConversionSerializer,
    AdminInstituteEditSerializer,
    AdminInstituteImagesSerializer,
    AdminInstituteListSerializer,
    AdminInstituteSerializer,
    AdminReportSummarySerializer,
    AdminReviewQueueSerializer,
    AdminSerializer,
    AdminTrainingContentSerializer,
    AdminTrainingCoverSerializer,
    AdminTrainingFeaturedSerializer,
    AdminTrainingListSerializer,
    AdminTrainingSerializer,
    DocumentReviewSerializer,
    ReasonSerializer,
    ReviewQueueQuerySerializer,
)
from apps.enquiries import services as enquiry_services
from apps.enquiries.models import Enquiry
from apps.institutes import services as institute_services
from apps.institutes.api.v1.serializers import GalleryReorderSerializer
from apps.institutes.api.v1.views import private_file_response
from apps.institutes.constants import DocumentStatus, InstituteStatus, MemberRole
from apps.institutes.models import (
    Institute,
    InstituteDocument,
    InstituteGalleryImage,
    InstituteLocation,
    InstituteMember,
)
from apps.training import services as training_services
from apps.training.api.v1.views import with_content
from apps.training.constants import TrainingStatus
from apps.training.models import Training
from apps.users.constants import Role
from apps.users.permissions import HasAnyPlatformPermission, HasPlatformPermission

User = get_user_model()


# counts: a correlated subquery per row, so a page never runs one query per row
def _count_of(rows):
    """How many `rows` belong to each row of the outer query (`rows` is filtered on an OuterRef).
    A subquery, so there is no join fan-out and no GROUP BY."""
    counted = rows.order_by().annotate(
        n=Func(F("pk"), function="COUNT", output_field=IntegerField())
    )
    return Coalesce(Subquery(counted.values("n"), output_field=IntegerField()), 0)


def _live_trainings_in_category():
    """Live trainings of a category and of its sub-categories: the training is approved and so is
    its institute. An expired, unpublished or cancelled training is no longer approved."""
    return _count_of(
        Training.objects.filter(
            status=TrainingStatus.APPROVED, institute__status=InstituteStatus.APPROVED
        ).filter(Q(category=OuterRef("pk")) | Q(category__parent=OuterRef("pk")))
    )


def _enquiries_in_category():
    """Every enquiry that came for a training of the category or of its sub-categories."""
    return _count_of(
        Enquiry.objects.filter(
            Q(training__category=OuterRef("pk"))
            | Q(training__category__parent=OuterRef("pk"))
        )
    )


def _enquiries_of_training():
    """Every enquiry of the training, any status and type."""
    return _count_of(Enquiry.objects.filter(training=OuterRef("pk")))


# dashboard
class AdminDashboardSummaryView(RetrieveAPIView):
    """The admin dashboard's cards in one call: `institutes`, `trainings` and `enquiries`, each with
    its own counts, unfiltered. A section is left out when the caller lacks its permission, and an
    admin with none of the three gets 403. One aggregate query per section."""

    serializer_class = AdminDashboardSummarySerializer
    permission_classes = [HasAnyPlatformPermission]
    required_permissions = (
        "users.manage_institutes",
        "users.manage_trainings",
        "users.manage_enquiries",
    )

    def get_object(self):
        user = self.request.user
        summary = {}
        if user.has_perm("users.manage_institutes"):
            summary["institutes"] = institute_services.admin_counts(
                Institute.objects.all()
            )
        if user.has_perm("users.manage_trainings"):
            summary["trainings"] = training_services.admin_counts(
                Training.objects.all()
            )
        if user.has_perm("users.manage_enquiries"):
            summary["enquiries"] = enquiry_services.admin_counts(Enquiry.objects.all())
        return summary


class AdminReviewQueueView(RetrieveAPIView):
    """The dashboard's "Needs your review" list: institutes waiting for approval (new or resubmitted),
    approved institutes whose owner uploaded a rejected document again, and submitted trainings,
    newest first. `?limit=` (default 5, at most 20) cuts the list, not `counts`. A kind is left
    out when the caller lacks its permission; an admin with neither gets 403. Not cached."""

    serializer_class = AdminReviewQueueSerializer
    permission_classes = [HasAnyPlatformPermission]
    required_permissions = ("users.manage_institutes", "users.manage_trainings")

    def get_object(self):
        query = ReviewQueueQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return selectors.review_queue(self.request.user, **query.validated_data)


# admins
class AdminViewSet(CreateListRetrieveUpdateViewSet):
    """Super Admin only. No DELETE: suspend through user/users/{id}/status/."""

    serializer_class = AdminSerializer
    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_admins"
    queryset = (
        User.objects.filter(role=Role.ADMIN)
        .prefetch_related("user_permissions")
        .order_by("-created_at", "-pk")
    )
    http_method_names = ["get", "post", "patch", "head", "options"]


# categories
class AdminCategoryViewSet(CreateListRetrieveUpdateViewSet):
    """No DELETE: deactivate with PATCH {"is_active": false}."""

    serializer_class = AdminCategorySerializer
    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_categories"
    lookup_field = "slug"
    lookup_value_regex = r"[-a-zA-Z0-9_]+"
    http_method_names = ["get", "post", "patch", "head", "options"]
    filter_backends = (DjangoFilterBackend, SearchFilter)
    filterset_class = AdminCategoryFilter
    search_fields = ("name",)
    queryset = (
        Category.objects.select_related("parent")
        .annotate(
            live_trainings_count=_live_trainings_in_category(),
            enquiries_count=_enquiries_in_category(),
        )
        .order_by("name", "pk")
    )

    def _detail(self, pk):
        # re-read through the annotated queryset, so the response of a create or an update
        # carries the counts too
        return self.get_serializer(self.get_queryset().get(pk=pk)).data

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = serializer.save()
        return Response(self._detail(category.pk), status=201)

    def partial_update(self, request, *args, **kwargs):
        category = self.get_object()
        serializer = self.get_serializer(category, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(self._detail(category.pk))


# institutes
def _trainings_count():
    """All trainings of the institute, any status. A correlated subquery: no join fan-out."""
    counted = (
        Training.objects.filter(institute=OuterRef("pk"))
        .order_by()
        .annotate(n=Func(F("pk"), function="COUNT", output_field=IntegerField()))
    )
    return Coalesce(Subquery(counted.values("n"), output_field=IntegerField()), 0)


def _owner_prefetch():
    return Prefetch(
        "members",
        queryset=InstituteMember.objects.filter(role=MemberRole.OWNER).select_related(
            "user"
        ),
        to_attr="owner_members",
    )


def _locations_queryset():
    return InstituteLocation.objects.select_related(
        "location", "location__district", "location__province"
    ).order_by("-is_main", "pk")


class StableOrderingFilter(OrderingFilter):
    """Adds -pk after any requested ordering, so rows with equal values keep a fixed order
    and pages never repeat or skip a row."""

    def get_ordering(self, request, queryset, view):
        ordering = super().get_ordering(request, queryset, view)
        if not ordering:
            return ordering
        ordering = list(ordering)
        if not any(field.lstrip("-") in ("pk", "id") for field in ordering):
            ordering.append("-pk")
        return ordering


class AdminInstituteViewSet(ReadOnlyViewSet):
    """List: ?status=PENDING,INFO_REQUESTED (the Pending tab), ?type=, ?search=, ?ordering=.
    Tab counts: GET summary/. Review history: GET {slug}/activity/.
    Default order: waiting for review first, then newest.
    PATCH {slug}/ edits the institute on its behalf, PATCH {slug}/images/ its images."""

    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_institutes"
    lookup_field = "slug"
    lookup_value_regex = r"[-a-zA-Z0-9_]+"
    filter_backends = (DjangoFilterBackend, SearchFilter, StableOrderingFilter)
    filterset_class = AdminInstituteFilter
    search_fields = ("name", "registration_number", "pan_vat_number")
    ordering_fields = ("name", "created_at", "status_rank")
    ordering = ("status_rank", "-created_at", "-pk")

    def get_serializer_class(self):
        if self.action == "list":
            return AdminInstituteListSerializer
        return AdminInstituteSerializer

    def get_queryset(self):
        queryset = Institute.objects.annotate(
            # PENDING first, then INFO_REQUESTED, then the rest
            status_rank=Case(
                When(status=InstituteStatus.PENDING, then=Value(0)),
                When(status=InstituteStatus.INFO_REQUESTED, then=Value(1)),
                default=Value(2),
                output_field=IntegerField(),
            )
        )
        if self.action == "list":
            return (
                queryset.select_related("contact")
                .prefetch_related(
                    Prefetch(
                        "locations",
                        queryset=_locations_queryset().filter(is_active=True),
                    )
                )
                .annotate(
                    trainings_count=_trainings_count(),
                    pending_documents_count=selectors.pending_documents_count(),
                )
            )
        return (
            queryset.select_related("contact", "ceo")
            .prefetch_related(
                Prefetch(
                    "documents",
                    queryset=InstituteDocument.objects.select_related(
                        "uploaded_by"
                    ).order_by("pk"),
                ),
                Prefetch(
                    "gallery",
                    queryset=InstituteGalleryImage.objects.order_by("position", "pk"),
                ),
                "social_links",
                Prefetch("locations", queryset=_locations_queryset()),
                _owner_prefetch(),
            )
            .annotate(trainings_count=_trainings_count())
        )

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """Counts for the tabs. `pending` includes the institutes waiting for the owner's reply
        (INFO_REQUESTED). `by_status` has the raw counts. `documents_to_verify` is the number of
        approved institutes with an uploaded document still to review."""
        rows = Institute.objects.order_by().values("status").annotate(n=Count("pk"))
        by_status = {code: 0 for code, _ in InstituteStatus.CHOICES}
        by_status.update({row["status"]: row["n"] for row in rows})
        tabs = {
            "all": sum(by_status.values()),
            "pending": by_status[InstituteStatus.PENDING]
            + by_status[InstituteStatus.INFO_REQUESTED],
            "approved": by_status[InstituteStatus.APPROVED],
            "rejected": by_status[InstituteStatus.REJECTED],
            "suspended": by_status[InstituteStatus.SUSPENDED],
        }
        # approved institutes that uploaded a document after approval and wait for a review
        documents_to_verify = (
            InstituteDocument.objects.filter(
                status__in=DocumentStatus.AWAITING_REVIEW,
                institute__status=InstituteStatus.APPROVED,
            )
            .values("institute")
            .distinct()
            .count()
        )
        return Response(
            {
                "tabs": tabs,
                "by_status": by_status,
                "documents_to_verify": documents_to_verify,
            }
        )

    @action(detail=True, methods=["get"])
    def activity(self, request, *args, **kwargs):
        """Registration, training submissions and status changes of the institute, newest first."""
        institute = get_object_or_404(
            Institute.objects.only("id", "created_at"), slug=kwargs["slug"]
        )
        return Response({"results": selectors.institute_activity(institute)})

    def _review(self, request, service, *, with_reason):
        kwargs = {}
        if with_reason:
            serializer = ReasonSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            kwargs["reason"] = serializer.validated_data["reason"]
        return self._respond(service(self.get_object(), by=request.user, **kwargs))

    def _respond(self, institute):
        # re-read through the viewset queryset so documents and owner are prefetched
        return Response(
            AdminInstituteSerializer(
                self.get_queryset().get(pk=institute.pk),
                context=self.get_serializer_context(),
            ).data
        )

    def _edit(self, request, serializer_class):
        serializer = serializer_class(
            self.get_object(),
            data=request.data,
            partial=True,
            context=self.get_serializer_context(),
        )
        serializer.is_valid(raise_exception=True)
        return self._respond(serializer.save())

    def partial_update(self, request, *args, **kwargs):
        return self._edit(request, AdminInstituteEditSerializer)

    @action(
        detail=True, methods=["patch"], parser_classes=[MultiPartParser, FormParser]
    )
    def images(self, request, *args, **kwargs):
        return self._edit(request, AdminInstituteImagesSerializer)

    @action(detail=True, methods=["post"])
    def resubmit(self, request, *args, **kwargs):
        """INFO_REQUESTED or REJECTED back to PENDING, after an admin fixed the details."""
        return self._review(request, institute_services.resubmit, with_reason=False)

    @action(detail=True, methods=["post"])
    def approve(self, request, *args, **kwargs):
        return self._review(request, institute_services.approve, with_reason=False)

    @action(detail=True, methods=["post"])
    def reject(self, request, *args, **kwargs):
        return self._review(request, institute_services.reject, with_reason=True)

    @action(detail=True, methods=["post"], url_path="request-info")
    def request_info(self, request, *args, **kwargs):
        return self._review(request, institute_services.request_info, with_reason=True)

    @action(detail=True, methods=["post"])
    def suspend(self, request, *args, **kwargs):
        return self._review(request, institute_services.suspend, with_reason=True)

    @action(detail=True, methods=["post"])
    def reinstate(self, request, *args, **kwargs):
        """Lift a suspension: SUSPENDED back to APPROVED."""
        return self._review(request, institute_services.reinstate, with_reason=False)


class InstituteChildMixin:
    """For the rows of one institute, named by `institute_slug` in the URL."""

    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_institutes"

    def get_institute(self):
        return get_object_or_404(Institute, slug=self.kwargs["institute_slug"])

    def get_queryset(self):
        queryset = super().get_queryset()
        if getattr(self, "swagger_fake_view", False):
            return queryset.none()
        return queryset.filter(
            institute__slug=self.kwargs["institute_slug"]
        ).select_related("institute")

    def perform_create(self, serializer):
        serializer.save(institute=self.get_institute())


class AdminDocumentCreateView(InstituteChildMixin, CreateAPIView):
    """POST multipart `name`, `file`: upload for the institute. VERIFIED at once."""

    serializer_class = AdminDocumentUploadSerializer
    parser_classes = [MultiPartParser, FormParser]
    queryset = InstituteDocument.objects.all()


class AdminDocumentReplaceView(InstituteChildMixin, UpdateAPIView):
    """PATCH multipart `file`: replace a rejected document. VERIFIED at once."""

    serializer_class = AdminDocumentUploadSerializer
    parser_classes = [MultiPartParser, FormParser]
    http_method_names = ["patch", "head", "options"]
    queryset = InstituteDocument.objects.all()


class AdminGalleryViewSet(InstituteChildMixin, CreateListUpdateDestroyViewSet):
    serializer_class = AdminGalleryImageSerializer
    lookup_value_regex = r"[0-9]+"
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]
    queryset = InstituteGalleryImage.objects.order_by("position", "pk")

    def perform_destroy(self, instance):
        services.delete_gallery_image(instance, by=self.request.user)

    @action(detail=False, methods=["post"])
    def reorder(self, request, *args, **kwargs):
        serializer = GalleryReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.reorder_gallery(
            self.get_institute(), serializer.validated_data["ids"], by=request.user
        )
        return Response(self.get_serializer(self.get_queryset(), many=True).data)


class AdminDocumentView(GenericAPIView):
    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_institutes"
    serializer_class = DocumentReviewSerializer
    queryset = (
        InstituteDocument.objects.none()
    )  # only for schema generation; patch() looks the row up itself

    def patch(self, request, institute_slug, pk):
        document = get_object_or_404(
            InstituteDocument, pk=pk, institute__slug=institute_slug
        )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        document = institute_services.review_document(
            document,
            status=serializer.validated_data["status"],
            reason=serializer.validated_data.get("reason", ""),
            by=request.user,
        )
        return Response(
            AdminDocumentSerializer(
                document, context=self.get_serializer_context()
            ).data
        )


class AdminDocumentDownloadView(APIView):
    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_institutes"

    def get(self, request, institute_slug, pk):
        return private_file_response(
            get_object_or_404(InstituteDocument, pk=pk, institute__slug=institute_slug)
        )


# trainings
class AdminTrainingViewSet(ReadOnlyViewSet):
    """Review queue: ?status=SUBMITTED. PATCH takes only {"is_featured": true|false}. On an
    institute's behalf: POST adds a draft, {slug}/content/ reads and edits it, {slug}/cover/ sets
    its image, {slug}/publish/ puts an admin's draft live, {slug}/submit/ sends any other to review."""

    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_trainings"
    lookup_field = "slug"
    lookup_value_regex = r"[-a-zA-Z0-9_]+"
    http_method_names = ["get", "post", "patch", "head", "options"]
    filter_backends = (DjangoFilterBackend, SearchFilter)
    filterset_class = AdminTrainingFilter
    search_fields = ("title", "institute__name")
    queryset = (
        Training.objects.select_related(
            "institute", "category__parent", "venue__location", "created_by"
        )
        .annotate(enquiries_count=_enquiries_of_training())
        .order_by("-created_at", "-pk")
    )

    def get_serializer_class(self):
        if self.action == "list":
            return AdminTrainingListSerializer
        if self.action in ("request_changes", "reject"):
            return ReasonSerializer
        if self.action == "partial_update":
            return AdminTrainingFeaturedSerializer
        if self.action in ("create", "content"):
            return AdminTrainingContentSerializer
        if self.action == "cover":
            return AdminTrainingCoverSerializer
        return AdminTrainingSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            return queryset
        return with_content(queryset)

    def _review(self, request, service, *, with_reason, **extra):
        kwargs = dict(extra)
        if with_reason:
            serializer = ReasonSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            kwargs["reason"] = serializer.validated_data["reason"]
        return self._respond(service(self.get_object(), by=request.user, **kwargs))

    def _respond(self, training, status=200):
        return Response(
            AdminTrainingSerializer(
                self.get_queryset().get(pk=training.pk),
                context=self.get_serializer_context(),
            ).data,
            status=status,
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return self._respond(serializer.save(), status=201)

    @action(detail=True, methods=["get", "patch"])
    def content(self, request, *args, **kwargs):
        """The training in the shape of the form: GET fills it, PATCH saves it. An approved
        training goes back to review; one that waits for review stays there."""
        training = self.get_object()
        if request.method == "GET":
            return Response(self.get_serializer(training).data)
        serializer = self.get_serializer(training, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        return self._respond(serializer.save())

    @action(detail=True, methods=["post"], parser_classes=[MultiPartParser, FormParser])
    def cover(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object(), data=request.data)
        serializer.is_valid(raise_exception=True)
        return self._respond(serializer.save())

    @action(detail=True, methods=["post"])
    def publish(self, request, *args, **kwargs):
        return self._review(request, services.publish_training, with_reason=False)

    @action(detail=True, methods=["post"])
    def submit(self, request, *args, **kwargs):
        return self._review(request, services.submit_training, with_reason=False)

    def partial_update(self, request, *args, **kwargs):
        """PATCH {"is_featured": true|false}: feature or un-feature an approved training."""
        serializer = AdminTrainingFeaturedSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return self._review(
            request,
            training_services.set_featured,
            with_reason=False,
            featured=serializer.validated_data["is_featured"],
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, *args, **kwargs):
        return self._review(request, training_services.approve, with_reason=False)

    @action(detail=True, methods=["post"], url_path="request-changes")
    def request_changes(self, request, *args, **kwargs):
        return self._review(
            request, training_services.request_changes, with_reason=True
        )

    @action(detail=True, methods=["post"])
    def reject(self, request, *args, **kwargs):
        return self._review(request, training_services.reject, with_reason=True)


# enquiries
class AdminEnquiryViewSet(ListViewSet):
    """Monitor: every enquiry of every institute. Read-only; the institutes' own staff
    change statuses in the portal. ?status= ?type= ?institute=<slug> ?category=<slug>
    filter, ?search= matches the visitor's name, the training title or the institute."""

    serializer_class = AdminEnquiryListSerializer
    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_enquiries"
    filter_backends = (DjangoFilterBackend, SearchFilter)
    filterset_class = AdminEnquiryFilter
    search_fields = ("name", "training__title", "institute__name")
    queryset = Enquiry.objects.select_related(
        "institute", "training__category__parent"
    ).order_by("-created_at", "-pk")

    @action(detail=False, methods=["get"])
    def summary(self, request):
        """{"total", "converted"} of whatever the filters select."""
        return Response(
            enquiry_services.counts(self.filter_queryset(self.get_queryset()))
        )


# reports
class ReportAccess:
    """Every report: admins with `manage_enquiries`, reading every institute's enquiries."""

    permission_classes = [HasPlatformPermission]
    required_permission = "users.manage_enquiries"

    def get_enquiries(self):
        return Enquiry.objects.all()


class AdminReportSummaryView(ReportAccess, RetrieveAPIView):
    serializer_class = AdminReportSummarySerializer

    def get_object(self):
        return analytics_selectors.admin_summary(self.get_enquiries())


class AdminReportTrendView(ReportAccess, analytics_views.TrendView):
    pass


class AdminReportBreakdownView(ReportAccess, analytics_views.BreakdownView):
    pass


class AdminReportPeriodsView(ReportAccess, analytics_views.PeriodsView):
    pass


class AdminReportInstitutesView(ReportAccess, ListAPIView):
    """The conversion table: paged (limit / offset), most enquiries first."""

    serializer_class = AdminInstituteConversionSerializer

    def get_queryset(self):
        return analytics_selectors.institute_conversion(self.get_enquiries())
