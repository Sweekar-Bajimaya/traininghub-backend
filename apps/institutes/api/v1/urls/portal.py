from django.urls import path
from rest_framework import routers

from apps.institutes.api.v1 import views

app_name = "institutes_portal"

router = routers.DefaultRouter()
router.register("locations", views.PortalLocationViewSet, basename="portal-location")
router.register("documents", views.PortalDocumentViewSet, basename="portal-document")
router.register("gallery", views.PortalGalleryViewSet, basename="portal-gallery")
router.register(
    "social-links", views.PortalSocialLinkViewSet, basename="portal-social-link"
)

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="register"),
    path(
        "register/send-otp/",
        views.RegisterSendOTPView.as_view(),
        name="register-send-otp",
    ),
    path(
        "register/verify-otp/",
        views.RegisterVerifyOTPView.as_view(),
        name="register-verify-otp",
    ),
    path("profile/", views.InstituteProfileView.as_view(), name="profile"),
    path("cover-image/", views.PortalCoverView.as_view(), name="cover"),
    path(
        "action-required/",
        views.InstituteActionRequiredView.as_view(),
        name="action-required",
    ),
    path("summary/", views.InstituteSummaryView.as_view(), name="summary"),
    path("resubmit/", views.ResubmitView.as_view(), name="resubmit"),
    path(
        "documents/<int:pk>/download/",
        views.PortalDocumentDownloadView.as_view(),
        name="document-download",
    ),
    path("contact/", views.PortalContactView.as_view(), name="contact"),
    path("ceo/", views.PortalCEOView.as_view(), name="ceo"),
] + router.urls
