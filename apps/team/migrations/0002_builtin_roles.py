"""Adds the built-in roles, then gives everyone the access they have today: an admin's `manage_*`
grants become a role (a built-in one when it allows exactly the same), and institute staff become
Managers."""

from django.db import migrations

PLATFORM = (
    ("reviewer", "Institute Reviewer", "Checks institutes and trainings, and decides what goes live.",
     ["institutes.view", "institutes.review", "institutes.suspend", "trainings.view", "trainings.review"]),
    ("content", "Content Editor", "Fills in institutes and trainings on behalf. Can't approve them.",
     ["institutes.view", "institutes.edit", "trainings.view", "trainings.edit", "categories.view", "categories.edit"]),
    ("support", "Support", "Answers institutes' questions and handles account problems.",
     ["institutes.view", "trainings.view", "enquiries.view", "accounts.suspend"]),
    ("analyst", "Analyst", "Reads reports and enquiry activity.", ["enquiries.view", "reports.view"]),
)
INSTITUTE = (
    ("manager", "Manager", "Runs the institute day to day. Everything except the team.",
     ["profile.view", "profile.edit", "profile.documents", "trainings.view", "trainings.edit",
      "trainings.publish", "trainings.delete", "enquiries.view", "enquiries.edit", "analytics.view"]),
    ("coordinator", "Training Coordinator", "Writes trainings and sends them for review.",
     ["profile.view", "trainings.view", "trainings.edit", "trainings.publish", "analytics.view"]),
    ("handler", "Enquiry Handler", "Calls visitors back and keeps enquiry statuses up to date.",
     ["trainings.view", "enquiries.view", "enquiries.edit"]),
    ("viewer", "Viewer", "Looks without changing anything. Doesn't see visitors' contact details.",
     ["profile.view", "trainings.view", "analytics.view"]),
)
# in catalogue order, which is the order a role stores its codes in
GRANTS = (
    ("manage_institutes", ["institutes.view", "institutes.edit", "institutes.review", "institutes.suspend"]),
    ("manage_trainings", ["trainings.view", "trainings.edit", "trainings.review"]),
    ("manage_categories", ["categories.view", "categories.edit"]),
    ("manage_enquiries", ["enquiries.view", "reports.view"]),
    ("manage_account_status", ["accounts.suspend"]),
)


def forwards(apps, schema_editor):
    Role = apps.get_model("team", "Role")
    User = apps.get_model("users", "User")
    Permission = apps.get_model("auth", "Permission")
    Invitation = apps.get_model("institutes", "InstituteInvitation")

    for scope, roles in (("PLATFORM", PLATFORM), ("INSTITUTE", INSTITUTE)):
        for key, name, description, permissions in roles:
            Role.objects.create(
                scope=scope, key=key, name=name, description=description, permissions=permissions
            )

    by_codes = {tuple(r.permissions): r for r in Role.objects.filter(scope="PLATFORM")}
    custom = 0
    for admin in User.objects.filter(role="ADMIN").order_by("pk"):
        held = set(
            admin.user_permissions.filter(content_type__app_label="users").values_list(
                "codename", flat=True
            )
        )
        codes = tuple(code for grant, codes in GRANTS if grant in held for code in codes)
        if not codes:
            continue  # no grants today, so no access
        if codes not in by_codes:
            custom += 1
            by_codes[codes] = Role.objects.create(
                scope="PLATFORM",
                name=f"Custom access {custom}",
                description="Made from the permissions granted before roles. Rename it.",
                permissions=list(codes),
            )
        User.objects.filter(pk=admin.pk).update(access_role=by_codes[codes])

    manager = Role.objects.get(key="manager")
    User.objects.filter(membership__role="STAFF").update(access_role=manager)
    Invitation.objects.filter(status="PENDING").update(access_role=manager)

    Permission.objects.filter(
        content_type__app_label="users",
        codename__in=[*(grant for grant, _ in GRANTS), "manage_admins"],
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("team", "0001_initial"),
        ("users", "0003_access_role"),
        ("institutes", "0009_team_invitations"),
        ("auth", "0012_alter_user_first_name_max_length"),
        ("contenttypes", "0002_remove_content_type_name"),
    ]

    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
