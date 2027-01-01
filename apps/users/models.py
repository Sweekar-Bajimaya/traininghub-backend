import uuid

from django.contrib.auth.models import AbstractUser
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext as _

from apps.common.models.base import BaseModel
from apps.common.utils.helpers import get_upload_path
from apps.common.validators import validate_phone_number
from apps.institutes.constants import MemberRole
from apps.team.constants import PERMISSIONS, Scope
from apps.users.constants import GENDER_CHOICES, Role
from apps.users.manager import UserManager


class User(AbstractUser, BaseModel):
    username = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    first_name = None
    last_name = None
    full_name = models.CharField(_("full name"), max_length=150, blank=True, null=True)

    email = models.EmailField(
        _("email address"),
        unique=True,
        error_messages={
            "unique": _("A user with that email already exists."),
        },
    )

    # Below fields are optional
    profile_picture = models.ImageField(upload_to=get_upload_path, blank=True)

    role = models.CharField(
        max_length=20, choices=Role.CHOICES, default=Role.INSTITUTE_STAFF
    )
    # What an admin or an institute's staff member may do. Empty for the Super Admin and for owners,
    # who may do everything in their scope, and for anyone who was never given a role (nothing).
    access_role = models.ForeignKey(
        "team.Role",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="users",
    )
    # Codes this person holds on top of the role. They only add, and nobody else gets them.
    extra_permissions = ArrayField(
        models.CharField(max_length=40), default=list, blank=True
    )

    phone_number = models.CharField(
        _("phone number"),
        null=True,
        blank=True,
        validators=[validate_phone_number],
        max_length=25,
        error_messages={
            "unique": _("A user with that phone number already exists."),
        },
        unique=True,
    )
    gender = models.CharField(
        max_length=20, choices=GENDER_CHOICES, blank=True, null=True
    )

    objects = UserManager()

    EMAIL_FIELD = "email"
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="users_user_email_ci_unique",
                violation_error_message=_("A user with that email already exists."),
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(role=Role.SUPER_ADMIN, is_superuser=True)
                    | (~models.Q(role=Role.SUPER_ADMIN) & models.Q(is_superuser=False))
                ),
                name="users_user_superuser_matches_role",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(role__in=(Role.SUPER_ADMIN, Role.ADMIN), is_staff=True)
                    | models.Q(role=Role.INSTITUTE_STAFF, is_staff=False)
                ),
                name="users_user_staff_matches_role",
            ),
            models.UniqueConstraint(
                fields=["role"],
                condition=models.Q(role=Role.SUPER_ADMIN),
                name="users_user_single_super_admin",
                violation_error_message=_("There can be only one super admin."),
            ),
        ]
        indexes = [
            models.Index(
                fields=["role", "is_active"], name="users_user_role_active_idx"
            ),
        ]

    def __str__(self):
        return self.full_name or self.email

    def save(self, *args, **kwargs):
        # phone_number is unique, so "no phone" must be NULL, never ''.
        self.phone_number = self.phone_number or None
        # The role is the source of truth; the Django flags follow it so they
        # can never be set independently (e.g. from client input).
        self.is_superuser = self.role == Role.SUPER_ADMIN
        self.is_staff = self.role in (Role.SUPER_ADMIN, Role.ADMIN)
        super().save(*args, **kwargs)

    @property
    def is_super_admin(self):
        return self.role == Role.SUPER_ADMIN

    @property
    def is_platform_admin(self):
        return self.role in (Role.SUPER_ADMIN, Role.ADMIN)

    @property
    def is_team_lead(self):
        """The Super Admin, or the owner of an institute."""
        if self.is_platform_admin:
            return self.is_super_admin
        membership = getattr(self, "membership", None)
        return membership is not None and membership.role == MemberRole.OWNER

    @property
    def role_permissions(self):
        return self.access_role.permissions if self.access_role else []

    @property
    def permission_codes(self):
        scope = Scope.PLATFORM if self.is_platform_admin else Scope.INSTITUTE
        if self.is_team_lead:
            return PERMISSIONS[scope]
        held = {*self.role_permissions, *self.extra_permissions}
        return tuple(code for code in PERMISSIONS[scope] if code in held)

    def can(self, code):
        return code in self.permission_codes
