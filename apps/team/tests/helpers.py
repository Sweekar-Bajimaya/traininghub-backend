from django.contrib.auth import get_user_model

from apps.team.constants import PERMISSIONS, Scope
from apps.team.models import Role
from apps.users.constants import Role as UserRole

User = get_user_model()


def expand(codes, scope=Scope.PLATFORM):
    """("trainings", "enquiries.view") -> every "trainings.*" code plus "enquiries.view"."""
    return [c for c in PERMISSIONS[scope] if c in codes or c.split(".")[0] in codes]


def create_admin(*, email, password, full_name="Admin", permissions=()):
    """An admin whose custom role allows `permissions`; without any, an admin with no role."""
    codes = expand(permissions)
    role = None
    if codes:
        role, _ = Role.objects.get_or_create(
            scope=Scope.PLATFORM, name=f"Role of {email}"[:40], defaults={"permissions": codes}
        )
        Role.objects.filter(pk=role.pk).update(permissions=codes)
        role.refresh_from_db()
    return User.objects.create_user(
        email, password, full_name=full_name, role=UserRole.ADMIN, access_role=role
    )


def builtin(key):
    return Role.objects.get(key=key)
