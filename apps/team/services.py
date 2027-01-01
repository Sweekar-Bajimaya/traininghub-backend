"""The team of the Merojob platform (`institute=None`) or of one institute. Both follow the same
rules; only the scope of the roles and what happens to a leaver differ."""

import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django_q.tasks import async_task

from apps.institutes.constants import InvitationStatus, MemberRole
from apps.institutes.models import Institute, InstituteInvitation, InstituteMember
from apps.team.constants import LABELS, LEAD_NAMES, PERMISSIONS, Scope, TeamAction
from apps.team.models import Role, TeamLog
from apps.users import services as user_services
from apps.users.constants import Role as UserRole

User = get_user_model()


def scope_of(institute):
    return Scope.INSTITUTE if institute else Scope.PLATFORM


def roles_of(institute):
    """The built-in roles of the scope plus the team's own."""
    return Role.objects.filter(
        Q(institute=None) | Q(institute=institute), scope=scope_of(institute)
    )


def members_of(institute):
    if institute:
        return User.objects.filter(membership__institute=institute)
    return User.objects.filter(role__in=(UserRole.SUPER_ADMIN, UserRole.ADMIN))


def invitations_of(institute):
    """Waiting invitations, the expired ones included: they can be sent again."""
    return InstituteInvitation.objects.filter(
        institute=institute, status=InvitationStatus.PENDING
    )


def _log(institute, action, detail, *, by):
    TeamLog.objects.create(institute=institute, action=action, detail=detail, by=by)


def _label(user):
    return user.full_name or user.email


def _lock(institute):
    """One change to a team at a time. the Admin Team is locked through its Super Admin."""
    if institute:
        Institute.objects.select_for_update().get(pk=institute.pk)
    else:
        list(User.objects.select_for_update().filter(role=UserRole.SUPER_ADMIN))


def _check_role(institute, role):
    if not roles_of(institute).filter(pk=role.pk).exists():
        raise ValidationError({"role": "Choose a role of this team."})


# roles
def _with_view(scope, codes, *, field="permissions"):
    """In catalogue order, with the "view" each area needs."""
    unknown = set(codes) - set(PERMISSIONS[scope])
    if unknown:
        raise ValidationError({field: f"Unknown: {', '.join(sorted(unknown))}"})
    wanted = set(codes) | {f"{code.split('.')[0]}.view" for code in codes}
    return [code for code in PERMISSIONS[scope] if code in wanted]


def _clean_permissions(scope, codes):
    if not codes:
        raise ValidationError({"permissions": "Pick at least one permission."})
    return _with_view(scope, codes)


def _clean_name(institute, name, *, exclude=None):
    name = name.strip()
    taken = roles_of(institute).filter(name__iexact=name).exclude(pk=exclude).exists()
    if taken or name.lower() == LEAD_NAMES[scope_of(institute)].lower():
        raise ValidationError({"name": "Another role already has this name."})
    return name


@transaction.atomic
def create_role(institute, *, name, permissions, description="", by):
    _lock(institute)
    role = Role.objects.create(
        scope=scope_of(institute),
        institute=institute,
        name=_clean_name(institute, name),
        description=description.strip(),
        permissions=_clean_permissions(scope_of(institute), permissions),
    )
    _log(institute, TeamAction.ROLE_CREATED, role.name, by=by)
    return role


@transaction.atomic
def update_role(role, *, by, **fields):
    _lock(role.institute)
    role = Role.objects.select_for_update(of=("self",)).get(pk=role.pk)
    _refuse_builtin(role)
    if "name" in fields:
        role.name = _clean_name(role.institute, fields["name"], exclude=role.pk)
    if "description" in fields:
        role.description = fields["description"].strip()
    if "permissions" in fields:
        role.permissions = _clean_permissions(role.scope, fields["permissions"])
    role.save()
    _log(role.institute, TeamAction.ROLE_EDITED, role.name, by=by)
    return role


def _refuse_builtin(role):
    if role.is_builtin:
        raise ValidationError("A built-in role can't be changed. Duplicate it instead.")


@transaction.atomic
def delete_role(role, *, move_to=None, by):
    """People who hold the role, or are invited to it, move to `move_to`."""
    _lock(role.institute)
    role = Role.objects.select_for_update(of=("self",)).get(pk=role.pk)
    _refuse_builtin(role)
    invitations = InstituteInvitation.objects.filter(access_role=role)
    waiting = invitations.filter(status=InvitationStatus.PENDING)
    if role.users.exists() or waiting.exists():
        if move_to is None or move_to.pk == role.pk:
            raise ValidationError({"move_to": "Choose the role its people get instead."})
        _check_role(role.institute, move_to)
        role.users.update(access_role=move_to)
        waiting.update(access_role=move_to)
    invitations.update(access_role=None)  # accepted or revoked ones are only history
    _log(role.institute, TeamAction.ROLE_DELETED, role.name, by=by)
    role.delete()


# members
def _lock_member(institute, user):
    _lock(institute)
    user = members_of(institute).select_for_update(of=("self",)).get(pk=user.pk)
    if user.is_team_lead:
        raise ValidationError(f"The {LEAD_NAMES[scope_of(institute)]} can't be changed.")
    return user


def extras_of(user):
    """What the person holds on top of the role. A role that is edited later may cover an extra."""
    return [code for code in user.extra_permissions if code not in user.role_permissions]


@transaction.atomic
def change_access(institute, user, *, role=None, extra_permissions=None, by):
    """A new role, other extras, or both. What is not given stays. An extra the role also allows is
    dropped, so it doesn't come back when the person gets a smaller role later."""
    user = _lock_member(institute, user)
    old_role, old_extras = user.access_role, extras_of(user)
    role = role or old_role
    if role is None:
        raise ValidationError({"role": "Choose a role first."})
    _check_role(institute, role)
    wanted = old_extras if extra_permissions is None else extra_permissions
    scope = scope_of(institute)
    added = set(_with_view(scope, wanted, field="extra_permissions")) - set(role.permissions)
    # with the "view" of each area even if the role has it: the role may lose it later
    user.access_role, user.extra_permissions = role, _with_view(scope, added)
    user.save(update_fields=["access_role", "extra_permissions", "modified_at"])

    if role != old_role:
        old = old_role.name if old_role else "no role"
        _log(institute, TeamAction.ROLE_CHANGED, f"{_label(user)} from {old} to {role.name}", by=by)
    extras = extras_of(user)
    for action, codes in (
        (TeamAction.EXTRA_GIVEN, [c for c in extras if c not in old_extras]),
        (TeamAction.EXTRA_REMOVED, [c for c in old_extras if c not in user.permission_codes]),
    ):
        if codes:
            names = ", ".join(LABELS[scope][code] for code in codes)
            _log(institute, action, f"{_label(user)} ({names})", by=by)
    return user


@transaction.atomic
def set_admin_status(user, *, active, by):
    """Admin Team only: an admin who leaves is suspended, which can be undone."""
    user = _lock_member(None, user)
    user = user_services.set_status(user, active=active, by=by)
    _log(None, TeamAction.REACTIVATED if active else TeamAction.SUSPENDED, _label(user), by=by)
    return user


@transaction.atomic
def remove_member(institute, user, *, by):
    """Institute only: takes the person off the team and closes the account."""
    user = _lock_member(institute, user)
    InstituteMember.objects.filter(user=user).delete()
    user.access_role, user.extra_permissions = None, []
    user.save(update_fields=["access_role", "extra_permissions", "modified_at"])
    user_services.set_status(user, active=False, by=by)  # also revokes the refresh tokens
    _log(institute, TeamAction.REMOVED, _label(user), by=by)


# invitations
def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def _send(invitation):
    """A new token each time, so an older link stops working. The raw token exists only in the
    email and in memory: the database keeps a hash, and the queued task is not saved."""
    token = secrets.token_urlsafe(32)
    invitation.token_hash = _hash(token)
    invitation.expires_at = timezone.now() + timedelta(
        days=settings.INSTITUTE_INVITATION_TTL_DAYS
    )
    invitation.save()
    transaction.on_commit(
        lambda: async_task(
            "apps.institutes.tasks.send_invitation_email", invitation.pk, token, save=False
        )
    )
    return invitation


@transaction.atomic
def invite(institute, *, email, role, by):
    email = email.strip()
    _lock(institute)
    _check_role(institute, role)
    if User.objects.filter(email__iexact=email).exists():  # one team per person
        raise ValidationError({"email": "This email already has an account."})
    waiting = invitations_of(institute).filter(email__iexact=email)
    if waiting.filter(expires_at__gte=timezone.now()).exists():
        raise ValidationError({"email": "An invitation is already pending for this email."})
    waiting.update(status=InvitationStatus.REVOKED)  # an expired one must not block a new one
    invitation = _send(
        InstituteInvitation(institute=institute, email=email, access_role=role, invited_by=by)
    )
    _log(institute, TeamAction.INVITED, f"{email} as {role.name}", by=by)
    return invitation


def _lock_invitation(invitation):
    invitation = InstituteInvitation.objects.select_for_update().get(pk=invitation.pk)
    if invitation.status != InvitationStatus.PENDING:
        raise ValidationError("This invitation is no longer waiting.")
    return invitation


@transaction.atomic
def resend_invitation(invitation, *, by):
    invitation = _send(_lock_invitation(invitation))
    _log(invitation.institute, TeamAction.INVITE_RESENT, invitation.email, by=by)
    return invitation


@transaction.atomic
def revoke_invitation(invitation, *, by):
    invitation = _lock_invitation(invitation)
    invitation.status = InvitationStatus.REVOKED
    invitation.save(update_fields=["status", "modified_at"])
    _log(invitation.institute, TeamAction.INVITE_REVOKED, invitation.email, by=by)
    return invitation


def find_invitation(token, *, lock=False):
    """The waiting invitation behind a link, or a ValidationError."""
    queryset = InstituteInvitation.objects.select_related("institute", "access_role", "invited_by")
    if lock:
        queryset = queryset.select_for_update(of=("self",))
    invitation = queryset.filter(
        token_hash=_hash(token), status=InvitationStatus.PENDING, expires_at__gte=timezone.now()
    ).first()
    if invitation is None:
        raise ValidationError("This invitation is invalid or has expired.")
    return invitation


@transaction.atomic
def accept_invitation(*, token, full_name, password):
    invitation = find_invitation(token, lock=True)
    institute, role = invitation.institute, invitation.access_role
    if User.objects.filter(email__iexact=invitation.email).exists():
        raise ValidationError("This email already has an account.")
    user = User.objects.create_user(
        email=invitation.email,
        password=password,
        full_name=full_name,
        role=UserRole.INSTITUTE_STAFF if institute else UserRole.ADMIN,
        access_role=role,
    )
    if institute:
        InstituteMember.objects.create(user=user, institute=institute, role=MemberRole.STAFF)
    invitation.status = InvitationStatus.ACCEPTED
    invitation.save(update_fields=["status", "modified_at"])
    _log(institute, TeamAction.JOINED, role.name, by=user)
    return user
