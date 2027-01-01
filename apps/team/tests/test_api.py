import re
from datetime import timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import get_resolver
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import RefreshToken

from apps.institutes import tasks
from apps.institutes.constants import InstituteStatus, MemberRole
from apps.institutes.models import InstituteInvitation, InstituteMember
from apps.institutes.services import staff_users
from apps.institutes.tests.helpers import make_institute, reset_throttles
from apps.team.constants import PERMISSIONS, Scope, TeamAction
from apps.team.models import Role, TeamLog
from apps.team.permissions import HasRolePermission
from apps.team.tests.helpers import builtin, create_admin
from apps.users.constants import Role as UserRole
from apps.users.services import admins_with_permission

User = get_user_model()
PASSWORD = "Str0ng-pass-123!"
TEAM = "/api/v1/team/"


class TeamTestCase(APITestCase):
    def setUp(self):
        reset_throttles()
        self.root = User.objects.create_superuser("root@example.com", PASSWORD, full_name="Root")
        self.admin = create_admin(
            email="admin@example.com", password=PASSWORD, permissions=("institutes",)
        )
        self.institute, self.owner = make_institute(status=InstituteStatus.APPROVED)
        self.other, self.other_owner = make_institute("Other", email="other@example.com")
        self.staff = self.make_staff(self.institute, "staff@example.com", "manager")

    def make_staff(self, institute, email, key):
        user = User.objects.create_user(
            email, PASSWORD, role=UserRole.INSTITUTE_STAFF, access_role=builtin(key)
        )
        InstituteMember.objects.create(user=user, institute=institute, role=MemberRole.STAFF)
        return user

    def as_(self, user):
        self.client.force_authenticate(User.objects.get(pk=user.pk) if user else None)
        return self.client

    def custom(self, name="Front Desk", permissions=("enquiries.edit",), user=None):
        res = self.as_(user or self.owner).post(
            TEAM + "roles/", {"name": name, "permissions": list(permissions)}, format="json"
        )
        self.assertEqual(res.status_code, 201, res.data)
        return Role.objects.get(pk=res.data["id"])

    def invite(self, user=None, email="new@example.com", role=None):
        with mock.patch("apps.team.services.async_task") as queued, \
                self.captureOnCommitCallbacks(execute=True):
            res = self.as_(user or self.owner).post(
                TEAM + "invitations/",
                {"email": email, "role": (role or builtin("handler")).pk},
                format="json",
            )
        return res, queued.call_args.args[2] if queued.called else None


class AccessTests(TeamTestCase):
    def test_only_the_super_admin_and_owners_reach_the_team(self):
        for path in ("permissions/", "roles/", "members/", "invitations/", "activity/"):
            for user, expected in (
                (None, 401), (self.admin, 403), (self.staff, 403), (self.owner, 200), (self.root, 200),
            ):
                with self.subTest(path=path, user=getattr(user, "email", None)):
                    self.assertEqual(self.as_(user).get(TEAM + path).status_code, expected)

    def test_each_team_sees_only_itself(self):
        emails = lambda user: {
            row["email"] for row in self.as_(user).get(TEAM + "members/").data["results"]
        }
        self.assertEqual(emails(self.owner), {"owner@example.com", "staff@example.com"})
        self.assertEqual(emails(self.root), {"root@example.com", "admin@example.com"})
        mine = self.custom()
        for path in (f"roles/{mine.pk}/", f"members/{self.staff.pk}/"):
            self.assertEqual(self.as_(self.other_owner).delete(TEAM + path).status_code, 404)

    def test_every_view_names_a_permission_for_every_write(self):
        """A view that forgets one raises on the first write; find it here instead."""
        def patterns(resolver):
            for p in resolver.url_patterns:
                if hasattr(p, "url_patterns"):
                    yield from patterns(p)
                else:
                    yield p
        checked = set()
        for p in patterns(get_resolver()):
            view = getattr(p.callback, "cls", None) or getattr(p.callback, "view_class", None)
            classes = getattr(view, "permission_classes", ())
            if not any(isinstance(c, type) and issubclass(c, HasRolePermission) for c in classes):
                continue
            actions = getattr(p.callback, "actions", None) or {
                m: None for m in view.http_method_names if hasattr(view, m)
            }
            known = set(PERMISSIONS[Scope.PLATFORM]) | set(PERMISSIONS[Scope.INSTITUTE])
            for method, name in actions.items():
                if method == "options" or method not in view.http_method_names:
                    continue
                safe = method in ("get", "head")
                code = getattr(view, "action_permissions", {}).get(name) or getattr(
                    view, "read_permission" if safe else "write_permission", None
                )
                with self.subTest(view=view.__name__, method=method, action=name):
                    self.assertIn(code, known)
                checked.add(view.__name__)
        self.assertGreater(len(checked), 20)


class EnforcementTests(TeamTestCase):
    """One request per code, with a role that only has the area's View and then with the code."""

    def status(self, user, method, url, data=None):
        return getattr(self.as_(user), method)(url, data or {}, format="json").status_code

    def test_platform(self):
        slug, a = self.institute.slug, "/api/v1/admin/"
        cases = (
            ("institutes.edit", "patch", f"{a}institutes/{slug}/"),
            ("institutes.review", "post", f"{a}institutes/{slug}/approve/"),
            ("institutes.suspend", "post", f"{a}institutes/{slug}/suspend/"),
            ("trainings.edit", "post", f"{a}trainings/"),
            ("trainings.review", "post", f"{a}trainings/x/approve/"),
            ("categories.edit", "post", f"{a}categories/"),
            ("reports.view", "get", f"{a}reports/summary/"),
            ("enquiries.view", "get", f"{a}enquiries/"),
            ("accounts.suspend", "patch", f"/api/v1/user/users/{self.staff.pk}/status/", {"is_active": True}),
        )
        for i, (code, method, url, *data) in enumerate(cases):
            others = [c for c in PERMISSIONS[Scope.PLATFORM] if c != code]
            without = create_admin(email=f"no{i}@example.com", password=PASSWORD, permissions=others)
            having = create_admin(email=f"yes{i}@example.com", password=PASSWORD, permissions=(code,))
            with self.subTest(code=code):
                self.assertEqual(self.status(without, method, url, *data), 403)
                self.assertNotEqual(self.status(having, method, url, *data), 403)

    def test_institute(self):
        b = "/api/v1/institute/"
        cases = (
            ("profile.view", "get", b + "profile/"),
            ("profile.edit", "patch", b + "profile/"),
            ("profile.documents", "post", b + "documents/"),
            ("trainings.view", "get", b + "trainings/"),
            ("trainings.edit", "post", b + "trainings/"),
            ("trainings.publish", "post", b + "trainings/x/submit/"),
            ("trainings.delete", "delete", b + "trainings/x/"),
            ("enquiries.view", "get", b + "enquiries/"),
            ("enquiries.edit", "patch", b + "enquiries/1/"),
            ("analytics.view", "get", b + "analytics/summary/"),
        )
        role = Role.objects.create(
            scope=Scope.INSTITUTE, institute=self.institute, name="Test", permissions=[]
        )
        User.objects.filter(pk=self.staff.pk).update(access_role=role)
        for code, method, url in cases:
            with self.subTest(code=code):
                role.permissions = [c for c in PERMISSIONS[Scope.INSTITUTE] if c != code]
                role.save()
                self.assertEqual(self.status(self.staff, method, url), 403)
                role.permissions = [code]
                role.save()  # applies to the very next request
                self.assertNotEqual(self.status(self.staff, method, url), 403)

    def test_a_member_without_a_role_can_do_nothing(self):
        User.objects.filter(pk=self.staff.pk).update(access_role=None)
        self.assertEqual(self.status(self.staff, "get", "/api/v1/institute/trainings/"), 403)
        self.assertEqual(self.status(self.staff, "get", "/api/v1/institute/summary/"), 200)

    def test_the_summary_leaves_out_what_the_role_cannot_view(self):
        User.objects.filter(pk=self.staff.pk).update(access_role=builtin("viewer"))
        res = self.as_(self.staff).get("/api/v1/institute/summary/")
        self.assertEqual(set(res.data), {"trainings"})

    def test_the_profile_says_what_the_user_may_do(self):
        cases = (
            (self.root, "Super Admin", True, None, len(PERMISSIONS[Scope.PLATFORM])),
            (self.owner, "Owner", True, "Alpha Institute", len(PERMISSIONS[Scope.INSTITUTE])),
            (self.staff, "Manager", False, "Alpha Institute", len(PERMISSIONS[Scope.INSTITUTE])),
        )
        for user, role, lead, institute, count in cases:
            with self.subTest(user=user.email):
                data = self.as_(user).get("/api/v1/user/me/").data
                self.assertEqual((data["role_name"], data["is_team_lead"]), (role, lead))
                self.assertEqual((data["institute"] or {}).get("name"), institute)
                self.assertEqual(len(data["permissions"]), count)


class RoleTests(TeamTestCase):
    def test_create_adds_view_and_is_private_to_the_team(self):
        role = self.custom(permissions=("enquiries.edit",))
        self.assertEqual(role.permissions, ["enquiries.view", "enquiries.edit"])
        names = lambda user: [r["name"] for r in self.as_(user).get(TEAM + "roles/").data]
        self.assertIn("Front Desk", names(self.owner))
        self.assertNotIn("Front Desk", names(self.other_owner))
        self.assertNotIn("Front Desk", names(self.root))
        self.custom(name="Front Desk", user=self.other_owner)  # the name is free elsewhere

    def test_bad_roles_are_refused(self):
        self.custom()
        for body, field in (
            ({"name": "front desk", "permissions": ["trainings.view"]}, "name"),
            ({"name": "Manager", "permissions": ["trainings.view"]}, "name"),
            ({"name": "owner", "permissions": ["trainings.view"]}, "name"),
            ({"name": "Empty", "permissions": []}, "permissions"),
            ({"name": "Other portal", "permissions": ["institutes.review"]}, "permissions"),
        ):
            with self.subTest(body=body):
                res = self.as_(self.owner).post(TEAM + "roles/", body, format="json")
                self.assertEqual(res.status_code, 400)
                self.assertIn(field, res.data)

    def test_a_builtin_role_is_read_only(self):
        url = f"{TEAM}roles/{builtin('viewer').pk}/"
        self.assertEqual(self.as_(self.owner).patch(url, {"name": "X"}).status_code, 400)
        self.assertEqual(self.client.delete(url).status_code, 400)

    def test_delete_moves_people_and_waiting_invitations(self):
        role = self.custom()
        User.objects.filter(pk=self.staff.pk).update(access_role=role)
        self.assertEqual(self.invite(role=role)[0].status_code, 201)
        url = f"{TEAM}roles/{role.pk}/"
        self.assertEqual(self.as_(self.owner).delete(url).status_code, 400)
        theirs = self.custom(name="Theirs", user=self.other_owner)
        for bad in (role.pk, theirs.pk):
            self.assertEqual(self.as_(self.owner).delete(f"{url}?move_to={bad}").status_code, 400)
        viewer = builtin("viewer")
        self.assertEqual(self.client.delete(f"{url}?move_to={viewer.pk}").status_code, 204)
        self.staff.refresh_from_db()
        self.assertEqual(self.staff.access_role, viewer)
        self.assertEqual(InstituteInvitation.objects.get().access_role, viewer)

    def test_counts_only_this_teams_members(self):
        self.make_staff(self.other, "x@example.com", "manager")
        rows = {r["name"]: r["members_count"] for r in self.as_(self.owner).get(TEAM + "roles/").data}
        self.assertEqual((rows["Manager"], rows["Viewer"]), (1, 0))


class MemberTests(TeamTestCase):
    def test_change_role_is_logged(self):
        res = self.as_(self.owner).patch(
            f"{TEAM}members/{self.staff.pk}/", {"role": builtin("viewer").pk}, format="json"
        )
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["role"]["name"], "Viewer")
        log = TeamLog.objects.get()
        self.assertEqual(log.detail, "staff@example.com from Manager to Viewer")
        row = self.client.get(TEAM + "activity/").data["results"][0]
        self.assertEqual((row["by"], row["action_text"]), ("Owner", "changed the role of"))

    def access(self, user=None, by=None, **data):
        url = f"{TEAM}members/{(user or self.staff).pk}/"
        return self.as_(by or self.owner).patch(url, data, format="json")

    def test_an_extra_is_for_one_person_and_applies_at_once(self):
        handler = self.make_staff(self.institute, "handler@example.com", "handler")
        twin = self.make_staff(self.institute, "twin@example.com", "handler")
        analytics = "/api/v1/institute/analytics/trend/"
        self.assertEqual(self.as_(handler).get(analytics).status_code, 403)
        res = self.access(handler, extra_permissions=["profile.edit", "analytics.view"])
        self.assertEqual(res.status_code, 200, res.data)
        self.assertEqual(res.data["role"]["name"], "Enquiry Handler")
        extras = ["profile.view", "profile.edit", "analytics.view"]  # with the area's "view"
        self.assertEqual(res.data["extra_permissions"], extras)
        self.assertEqual(
            TeamLog.objects.get().detail,
            "handler@example.com (My Institute: View, My Institute: Edit profile, Analytics: View)",
        )
        self.assertNotEqual(self.as_(handler).get(analytics).status_code, 403)
        self.assertEqual(self.as_(twin).get(analytics).status_code, 403)
        self.assertIn("analytics.view", self.as_(handler).get("/api/v1/user/me/").data["permissions"])
        res = self.access(handler, extra_permissions=[])
        self.assertEqual(res.data["extra_permissions"], [])
        self.assertEqual(self.as_(handler).get(analytics).status_code, 403)
        self.assertTrue(TeamLog.objects.filter(action=TeamAction.EXTRA_REMOVED).exists())

    def test_extras_when_the_role_changes(self):
        viewer, manager = builtin("viewer").pk, builtin("manager").pk
        self.access(role=viewer, extra_permissions=["trainings.edit"])
        res = self.access(role=builtin("handler").pk)  # extras not sent: they stay
        self.assertEqual(res.data["extra_permissions"], ["trainings.edit"])
        res = self.access(role=manager)  # covered by the role
        self.assertEqual(res.data["extra_permissions"], [])
        self.assertFalse(TeamLog.objects.filter(action=TeamAction.EXTRA_REMOVED).exists())
        res = self.access(role=viewer)  # and it doesn't come back
        self.assertEqual(res.data["extra_permissions"], [])

    def test_an_extra_keeps_its_view_when_the_role_loses_it(self):
        role = self.custom(permissions=("enquiries.view", "trainings.view"))
        res = self.access(role=role.pk, extra_permissions=["enquiries.edit"])
        self.assertEqual(res.data["extra_permissions"], ["enquiries.edit"])
        self.as_(self.owner).patch(
            f"{TEAM}roles/{role.pk}/", {"permissions": ["trainings.view"]}, format="json"
        )
        staff = User.objects.get(pk=self.staff.pk)
        self.assertEqual(
            staff.permission_codes, ("trainings.view", "enquiries.view", "enquiries.edit")
        )

    def test_bad_extras_are_refused(self):
        for code in ("institutes.view", "team.manage", "nope"):
            with self.subTest(code=code):
                self.assertEqual(self.access(extra_permissions=[code]).status_code, 400)
        norole = create_admin(email="norole@example.com", password=PASSWORD)
        res = self.access(norole, by=self.root, extra_permissions=["reports.view"])
        self.assertEqual(res.status_code, 400)
        self.assertIn("role", res.data)
        res = self.access(self.owner, extra_permissions=["analytics.view"])
        self.assertEqual(res.status_code, 400)
        self.assertEqual(self.access(by=self.staff, extra_permissions=[]).status_code, 403)

    def test_a_role_of_the_other_portal_is_refused(self):
        res = self.as_(self.owner).patch(
            f"{TEAM}members/{self.staff.pk}/", {"role": builtin("reviewer").pk}, format="json"
        )
        self.assertEqual(res.status_code, 400)

    def test_the_lead_cannot_be_changed_or_removed(self):
        for user, key, leave in (
            (self.owner, "viewer", "delete"), (self.root, "analyst", "post"),
        ):
            url = f"{TEAM}members/{user.pk}/"
            res = self.as_(user).patch(url, {"role": builtin(key).pk}, format="json")
            self.assertEqual(res.status_code, 400)
            res = getattr(self.client, leave)(url + ("suspend/" if leave == "post" else ""))
            self.assertEqual(res.status_code, 400)

    def test_remove_closes_the_account(self):
        refresh = RefreshToken.for_user(self.staff)
        url = f"{TEAM}members/{self.staff.pk}/"
        self.assertEqual(self.as_(self.owner).post(url + "suspend/").status_code, 405)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.staff.refresh_from_db()
        self.assertFalse(self.staff.is_active)
        self.assertFalse(InstituteMember.objects.filter(user=self.staff).exists())
        self.assertTrue(BlacklistedToken.objects.filter(token__jti=refresh["jti"]).exists())

    def test_suspend_and_reactivate_an_admin(self):
        url = f"{TEAM}members/{self.admin.pk}/"
        self.assertEqual(self.as_(self.root).delete(url).status_code, 405)
        self.assertFalse(self.client.post(url + "suspend/").data["is_active"])
        self.assertTrue(self.client.post(url + "reactivate/").data["is_active"])
        self.assertEqual(
            set(TeamLog.objects.values_list("action", flat=True)),
            {TeamAction.SUSPENDED, TeamAction.REACTIVATED},
        )

    def test_lists_cost_a_constant_number_of_queries(self):
        for path in ("members/", "roles/", "invitations/", "activity/"):
            self.invite(email=f"first-{path[0]}@example.com")
            with self.subTest(path=path):
                with CaptureQueriesContext(connection) as one:
                    self.as_(self.owner).get(TEAM + path)
                for i in range(4):
                    self.make_staff(self.institute, f"{path[0]}{i}@example.com", "viewer")
                    self.invite(email=f"more-{path[0]}{i}@example.com")
                with CaptureQueriesContext(connection) as many:
                    self.as_(self.owner).get(TEAM + path)
                self.assertEqual(len(one), len(many))


class InvitationTests(TeamTestCase):
    accept_url = TEAM + "invitations/accept/"

    def accept(self, token, **extra):
        return APIClient().post(
            self.accept_url, {"token": token, "full_name": "New", "password": PASSWORD, **extra}
        )

    def test_both_teams_invite_and_the_account_gets_the_role(self):
        for lead, key, role, name in (
            (self.owner, "handler", UserRole.INSTITUTE_STAFF, "Alpha Institute"),
            (self.root, "analyst", UserRole.ADMIN, "Admin Team"),
        ):
            with self.subTest(team=name):
                email = f"{key}@example.com"
                res, token = self.invite(lead, email, builtin(key))
                self.assertEqual(res.status_code, 201, res.data)
                self.assertNotIn(token, str(res.data))
                preview = APIClient().get(self.accept_url, {"token": token}).data
                self.assertEqual((preview["team_name"], preview["email"]), (name, email))
                self.assertEqual(self.accept(token).status_code, 201)
                user = User.objects.get(email=email)
                self.assertEqual((user.role, user.access_role.key), (role, key))
                login = APIClient().post(
                    "/api/v1/user/auth/login/", {"email": email, "password": PASSWORD}
                )
                self.assertEqual(login.data["user"]["permissions"], builtin(key).permissions)
                self.assertEqual(self.accept(token).status_code, 400)  # works once

    def test_refused_emails_and_roles(self):
        self.assertEqual(self.invite()[0].status_code, 201)
        for email in ("NEW@example.com", "admin@example.com"):
            self.assertIn("email", self.invite(email=email)[0].data)
        self.assertEqual(
            self.invite(email="x@example.com", role=builtin("analyst"))[0].status_code, 400
        )
        self.assertEqual(self.invite(self.root)[0].status_code, 400)  # an institute's role

    def test_resend_replaces_the_link_and_revives_an_expired_one(self):
        res, old = self.invite()
        InstituteInvitation.objects.update(expires_at=timezone.now() - timedelta(days=1))
        self.assertEqual(self.accept(old).status_code, 400)
        self.assertTrue(self.client.get(TEAM + "invitations/").data["results"][0]["is_expired"])
        with mock.patch("apps.team.services.async_task") as queued, \
                self.captureOnCommitCallbacks(execute=True):
            self.client.post(f"{TEAM}invitations/{res.data['id']}/resend/")
        self.assertEqual(self.accept(old).status_code, 400)
        self.assertEqual(self.accept(queued.call_args.args[2]).status_code, 201)

    def test_an_expired_invitation_does_not_block_a_new_one(self):
        self.invite()
        InstituteInvitation.objects.update(expires_at=timezone.now() - timedelta(days=1))
        self.assertEqual(self.invite()[0].status_code, 201)

    def test_revoke(self):
        res, token = self.invite()
        url = f"{TEAM}invitations/{res.data['id']}/"
        self.assertEqual(self.as_(self.other_owner).delete(url).status_code, 404)
        self.assertEqual(self.as_(self.owner).delete(url).status_code, 204)
        self.assertEqual(self.accept(token).status_code, 400)
        self.assertEqual(self.client.get(TEAM + "invitations/").data["results"], [])

    def test_a_weak_password_is_refused_and_accepting_is_throttled(self):
        _, token = self.invite()
        self.assertEqual(self.accept(token, password="123").status_code, 400)
        for _ in range(9):
            self.accept("nonsense")
        self.assertEqual(self.accept("nonsense").status_code, 429)
        self.assertEqual(APIClient().get(self.accept_url, {"token": token}).status_code, 200)

    def test_the_email_names_the_team_and_the_role(self):
        for lead, key, team in (
            (self.owner, "handler", "Alpha Institute"), (self.root, "analyst", "Admin Team"),
        ):
            res, token = self.invite(lead, f"{key}@example.com", builtin(key))
            tasks.send_invitation_email(res.data["id"], token)
            sent = mail.outbox[-1]
            self.assertIn(team, sent.subject)
            self.assertIn(f"/accept-invitation?token={token}", sent.body)
            html = sent.alternatives[0][0]
            self.assertIn(builtin(key).name, re.sub(r"\s+", " ", html))


class NotificationAudienceTests(TeamTestCase):
    def test_only_people_who_can_open_it_are_told(self):
        viewer = self.make_staff(self.institute, "viewer@example.com", "viewer")
        told = set(staff_users(self.institute, permission="enquiries.view"))
        self.assertEqual(told, {self.owner, self.staff})
        self.assertIn(viewer, staff_users(self.institute))

    def test_people_with_an_extra_are_told_too(self):
        viewer = self.make_staff(self.institute, "viewer@example.com", "viewer")
        User.objects.filter(pk=viewer.pk).update(extra_permissions=["enquiries.view"])
        self.assertIn(viewer, staff_users(self.institute, permission="enquiries.view"))
        self.assertNotIn(self.admin, admins_with_permission("reports.view"))
        User.objects.filter(pk=self.admin.pk).update(extra_permissions=["reports.view"])
        told = list(admins_with_permission("reports.view"))
        self.assertCountEqual(told, [self.root, self.admin])
