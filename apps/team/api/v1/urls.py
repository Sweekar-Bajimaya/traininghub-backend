from django.urls import path
from rest_framework import routers

from apps.team.api.v1 import views

app_name = "team"

router = routers.SimpleRouter()
router.register("roles", views.RoleViewSet, basename="role")
router.register("members", views.MemberViewSet, basename="member")
router.register("invitations", views.InvitationViewSet, basename="invitation")

urlpatterns = [
    path("permissions/", views.PermissionListView.as_view(), name="permissions"),
    path("activity/", views.ActivityView.as_view(), name="activity"),
    path("invitations/accept/", views.AcceptInvitationView.as_view(), name="invitation-accept"),
] + router.urls
