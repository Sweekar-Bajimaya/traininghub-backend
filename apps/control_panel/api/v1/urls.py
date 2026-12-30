from django.urls import path
from rest_framework import routers

from apps.control_panel.api.v1 import views

app_name = "control_panel"

router = routers.DefaultRouter()
router.register("users/admins", views.AdminViewSet, basename="admin-user")
router.register("categories", views.AdminCategoryViewSet, basename="admin-category")
router.register("institutes", views.AdminInstituteViewSet, basename="admin-institute")
router.register("trainings", views.AdminTrainingViewSet, basename="admin-training")
router.register(
    r"institutes/(?P<institute_slug>[-a-zA-Z0-9_]+)/gallery",
    views.AdminGalleryViewSet,
    basename="admin-gallery",
)
router.register("enquiries", views.AdminEnquiryViewSet, basename="admin-enquiry")

urlpatterns = [
    path(
        "dashboard/summary/",
        views.AdminDashboardSummaryView.as_view(),
        name="admin-dashboard-summary",
    ),
    path(
        "dashboard/review-queue/",
        views.AdminReviewQueueView.as_view(),
        name="admin-dashboard-review-queue",
    ),
    path(
        "institutes/<slug:institute_slug>/documents/",
        views.AdminDocumentCreateView.as_view(),
        name="admin-document-create",
    ),
    path(
        "institutes/<slug:institute_slug>/documents/<int:pk>/file/",
        views.AdminDocumentReplaceView.as_view(),
        name="admin-document-replace",
    ),
    path(
        "institutes/<slug:institute_slug>/documents/<int:pk>/",
        views.AdminDocumentView.as_view(),
        name="admin-document",
    ),
    path(
        "institutes/<slug:institute_slug>/documents/<int:pk>/download/",
        views.AdminDocumentDownloadView.as_view(),
        name="admin-document-download",
    ),
    path(
        "reports/summary/",
        views.AdminReportSummaryView.as_view(),
        name="admin-report-summary",
    ),
    path(
        "reports/trend/",
        views.AdminReportTrendView.as_view(),
        name="admin-report-trend",
    ),
    path(
        "reports/breakdown/",
        views.AdminReportBreakdownView.as_view(),
        name="admin-report-breakdown",
    ),
    path(
        "reports/institutes/",
        views.AdminReportInstitutesView.as_view(),
        name="admin-report-institutes",
    ),
    path(
        "reports/periods/",
        views.AdminReportPeriodsView.as_view(),
        name="admin-report-periods",
    ),
] + router.urls
