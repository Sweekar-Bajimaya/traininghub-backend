from django.db.models import Count, F, Q
from rest_framework.decorators import action
from rest_framework.exceptions import MethodNotAllowed
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.viewsets import (
    CreateListDestroyViewSet,
    CreateListUpdateDestroyViewSet,
    ListUpdateViewSet,
)
from apps.team import services
from apps.team.api.v1.serializers import (
    AcceptInvitationSerializer,
    InvitationPreviewSerializer,
    InvitationSerializer,
    MemberAccessSerializer,
    MemberSerializer,
    RoleDeleteSerializer,
    RoleSerializer,
    TeamLogSerializer,
)
from apps.team.constants import AREAS
from apps.team.models import TeamLog
from apps.team.permissions import IsTeamLead


class TeamMixin:
    """The caller's own team: an institute for an owner, None (Admin Team) for the Super Admin. There
    is no team id in any URL, so another team's row is always a 404."""

    permission_classes = [IsTeamLead]

    @property
    def institute(self):
        user = self.request.user
        return None if user.is_platform_admin else user.membership.institute

    def get_serializer_context(self):
        return {**super().get_serializer_context(), "institute": self.institute}


class PermissionListView(TeamMixin, APIView):
    """Everything a role of this team can allow, in display order."""

    def get(self, request):
        return Response(
            [
                {
                    "key": area,
                    "label": label,
                    "permissions": [
                        {"code": f"{area}.{code}", "label": text, "description": description}
                        for code, text, description in codes
                    ],
                }
                for area, label, codes in AREAS[services.scope_of(self.institute)]
            ]
        )


class RoleViewSet(TeamMixin, CreateListUpdateDestroyViewSet):
    """Built-in and custom roles. The Super Admin / Owner is not in the list: it can't be given.
    DELETE takes ?move_to=<role id> when somebody holds the role."""

    serializer_class = RoleSerializer
    pagination_class = None
    lookup_value_regex = r"[0-9]+"
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        members = services.members_of(self.institute).values("pk")
        return (
            services.roles_of(self.institute)
            .annotate(
                members_count=Count(
                    "users", filter=Q(users__in=members), distinct=True
                )
            )
            .order_by(F("institute_id").asc(nulls_first=True), "pk")  # built-in first
        )

    def destroy(self, request, *args, **kwargs):
        serializer = RoleDeleteSerializer(
            data=request.query_params, context=self.get_serializer_context()
        )
        serializer.is_valid(raise_exception=True)
        services.delete_role(self.get_object(), by=request.user, **serializer.validated_data)
        return Response(status=204)


class MemberViewSet(TeamMixin, ListUpdateViewSet):
    """PATCH {"role": id, "extra_permissions": [...]} changes what the person may do; a key that is
    left out stays as it is. the Admin Team suspends and reactivates; an institute removes (DELETE)."""

    serializer_class = MemberSerializer
    lookup_value_regex = r"[0-9]+"
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        return (
            services.members_of(self.institute)
            .select_related("access_role", "membership")
            .order_by("created_at", "pk")
        )

    def partial_update(self, request, *args, **kwargs):
        member = self.get_object()
        serializer = MemberAccessSerializer(
            data=request.data, context=self.get_serializer_context()
        )
        serializer.is_valid(raise_exception=True)
        member = services.change_access(
            self.institute, member, by=request.user, **serializer.validated_data
        )
        return Response(self.get_serializer(member).data)

    def destroy(self, request, *args, **kwargs):
        if self.institute is None:
            raise MethodNotAllowed("DELETE", detail="Suspend an admin instead.")
        services.remove_member(self.institute, self.get_object(), by=request.user)
        return Response(status=204)

    def _set_status(self, request, active):
        if self.institute is not None:
            raise MethodNotAllowed("POST", detail="Remove a member instead.")
        member = services.set_admin_status(self.get_object(), active=active, by=request.user)
        return Response(self.get_serializer(member).data)

    @action(detail=True, methods=["post"])
    def suspend(self, request, *args, **kwargs):
        return self._set_status(request, False)

    @action(detail=True, methods=["post"])
    def reactivate(self, request, *args, **kwargs):
        return self._set_status(request, True)


class InvitationViewSet(TeamMixin, CreateListDestroyViewSet):
    """Invitations that still wait for an answer. DELETE revokes."""

    serializer_class = InvitationSerializer
    lookup_value_regex = r"[0-9]+"

    def get_queryset(self):
        return (
            services.invitations_of(self.institute)
            .select_related("access_role")
            .order_by("-created_at", "-pk")
        )

    def perform_destroy(self, instance):
        services.revoke_invitation(instance, by=self.request.user)

    @action(detail=True, methods=["post"])
    def resend(self, request, *args, **kwargs):
        invitation = services.resend_invitation(self.get_object(), by=request.user)
        return Response(self.get_serializer(invitation).data)


class AcceptInvitationView(APIView):
    """Public. GET ?token= shows who invites whom; POST creates the account."""

    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_scope = "invitation_accept"

    def get_throttles(self):
        # opening the link must not use up the attempts to accept it
        return [] if self.request.method == "GET" else super().get_throttles()

    def get(self, request):
        invitation = services.find_invitation(request.query_params.get("token", ""))
        return Response(InvitationPreviewSerializer(invitation).data)

    def post(self, request):
        serializer = AcceptInvitationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=201)


class ActivityView(TeamMixin, ListAPIView):
    serializer_class = TeamLogSerializer

    def get_queryset(self):
        return (
            TeamLog.objects.filter(institute=self.institute)
            .select_related("by")
            .order_by("-created_at", "-pk")
        )
