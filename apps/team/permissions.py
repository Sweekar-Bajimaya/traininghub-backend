from django.core.exceptions import ImproperlyConfigured
from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.institutes.permissions import IsInstituteMember
from apps.users.permissions import IsPlatformAdmin


def required_code(view, request):
    """The code a request needs: `action_permissions[<action>]` on a viewset, else
    `read_permission` or `write_permission`. A write with no code is a mistake in the view, so it
    raises instead of letting the request through."""

    action = getattr(view, "action", None)
    code = getattr(view, "action_permissions", {}).get(action)
    if code is None:
        name = (
            "read_permission" if request.method in SAFE_METHODS else "write_permission"
        )
        code = getattr(view, name, None)
    if code is None:
        raise ImproperlyConfigured(
            f"{type(view).__name__}: no permission for {action or request.method}."
        )
    return code


class HasRolePermission:
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if request.method not in view.allowed_methods:
            return True
        return request.user.can(required_code(view, request))


class HasPlatformPermission(HasRolePermission, IsPlatformAdmin):
    """An Admin who holds the code the view names."""


class HasInstitutePermission(HasRolePermission, IsInstituteMember):
    """A member of an institute who holds the code the view names."""


class IsTeamLead(BasePermission):
    """The Super Admin, or the owner of an institute: the only people who manage a team."""

    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.is_team_lead)
