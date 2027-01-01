from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.db import models
from django.db.models.functions import Lower

from apps.common.models.base import BaseModel
from apps.team.constants import Scope, TeamAction


class Role(BaseModel):
    """A named set of permission codes. `key` marks a built-in role: shared by every team of its
    scope and read-only. A custom role belongs to the Admin Team (no institute) or to one institute."""

    scope = models.CharField(max_length=10, choices=Scope.CHOICES)
    institute = models.ForeignKey(
        "institutes.Institute",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="roles",
    )
    key = models.CharField(max_length=30, blank=True)
    name = models.CharField(max_length=40)
    description = models.CharField(max_length=120, blank=True)
    permissions = ArrayField(models.CharField(max_length=40), default=list)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                "institute",
                condition=models.Q(institute__isnull=False),
                name="team_role_name_per_institute",
            ),
            models.UniqueConstraint(
                Lower("name"),
                "scope",
                condition=models.Q(institute__isnull=True),
                name="team_role_name_shared",
            ),
            models.CheckConstraint(
                condition=models.Q(institute__isnull=True)
                | models.Q(scope=Scope.INSTITUTE, key=""),
                name="team_role_institute_is_custom",
            ),
            models.CheckConstraint(
                condition=models.Q(institute__isnull=False)
                | models.Q(scope=Scope.PLATFORM)
                | ~models.Q(key=""),
                name="team_role_shared_institute_is_builtin",
            ),
        ]

    def __str__(self):
        return self.name

    @property
    def is_builtin(self):
        return bool(self.key)


class TeamLog(BaseModel):
    """Append only: who changed the team, and what. No institute means the Admin Team. `detail`
    is plain text written at the time, so it still reads right after a rename or a delete."""

    institute = models.ForeignKey(
        "institutes.Institute",
        null=True,
        on_delete=models.CASCADE,
        related_name="team_logs",
    )
    by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+"
    )
    action = models.CharField(max_length=20, choices=TeamAction.CHOICES)
    detail = models.CharField(max_length=800)

    class Meta:
        indexes = [
            models.Index(fields=["institute", "-created_at"], name="team_log_team_idx")
        ]
