class Scope:
    PLATFORM = "PLATFORM"
    INSTITUTE = "INSTITUTE"
    CHOICES = ((PLATFORM, "Admin Team"), (INSTITUTE, "Institute team"))


AREAS = {
    Scope.PLATFORM: (
        (
            "institutes",
            "Training Institutes",
            (
                ("view", "View", "Open institutes, their details and documents"),
                (
                    "edit",
                    "Edit on behalf",
                    "Change details, upload or replace documents",
                ),
                (
                    "review",
                    "Approve or reject",
                    "Verify documents, approve, reject or request changes",
                ),
                ("suspend", "Suspend", "Hide an approved institute, or restore it"),
            ),
        ),
        (
            "trainings",
            "Training Approvals",
            (
                ("view", "View", "Open submitted and published trainings"),
                (
                    "edit",
                    "Add and edit on behalf",
                    "Write, edit and publish an institute's trainings",
                ),
                (
                    "review",
                    "Approve or reject",
                    "Approve, reject, request changes or feature",
                ),
            ),
        ),
        (
            "categories",
            "Categories",
            (
                ("view", "View", "See categories and sub-categories"),
                ("edit", "Manage", "Add, rename and hide categories"),
            ),
        ),
        (
            "enquiries",
            "Enquiries",
            (("view", "View", "Monitor enquiries. Phone and email stay hidden"),),
        ),
        (
            "reports",
            "Reports & Analytics",
            (("view", "View", "Open platform reports"),),
        ),
        (
            "accounts",
            "User accounts",
            (("suspend", "Suspend", "Block or restore an institute user's sign-in"),),
        ),
    ),
    Scope.INSTITUTE: (
        (
            "profile",
            "My Institute",
            (
                ("view", "View", "See the profile, gallery and documents"),
                (
                    "edit",
                    "Edit profile",
                    "Change details, contacts, gallery and locations",
                ),
                (
                    "documents",
                    "Manage documents",
                    "Upload and replace verification documents",
                ),
            ),
        ),
        (
            "trainings",
            "Trainings",
            (
                ("view", "View", "See all trainings and their status"),
                ("edit", "Add and edit", "Write drafts and edit trainings"),
                (
                    "publish",
                    "Submit and unpublish",
                    "Send for review, unpublish, republish or cancel",
                ),
                ("delete", "Delete", "Delete a draft training"),
            ),
        ),
        (
            "enquiries",
            "Enquiries",
            (
                ("view", "View", "See visitors' names, phone numbers and emails"),
                ("edit", "Follow up", "Change the status and add notes"),
            ),
        ),
        (
            "analytics",
            "Analytics",
            (("view", "View", "See enquiry and page view reports"),),
        ),
    ),
}

PERMISSIONS = {
    scope: tuple(f"{area}.{code}" for area, _, codes in areas for code, _, _ in codes)
    for scope, areas in AREAS.items()
}

LABELS = {
    scope: {
        f"{area}.{code}": f"{name}: {text}"
        for area, name, codes in areas
        for code, text, _ in codes
    }
    for scope, areas in AREAS.items()
}

LEAD_NAMES = {Scope.PLATFORM: "Super Admin", Scope.INSTITUTE: "Owner"}


class TeamAction:
    INVITED = "INVITED"
    INVITE_RESENT = "INVITE_RESENT"
    INVITE_REVOKED = "INVITE_REVOKED"
    JOINED = "JOINED"
    ROLE_CHANGED = "ROLE_CHANGED"
    EXTRA_GIVEN = "EXTRA_GIVEN"
    EXTRA_REMOVED = "EXTRA_REMOVED"
    SUSPENDED = "SUSPENDED"
    REACTIVATED = "REACTIVATED"
    REMOVED = "REMOVED"
    ROLE_CREATED = "ROLE_CREATED"
    ROLE_EDITED = "ROLE_EDITED"
    ROLE_DELETED = "ROLE_DELETED"
    CHOICES = (
        (INVITED, "invited"),
        (INVITE_RESENT, "sent a new invitation to"),
        (INVITE_REVOKED, "revoked the invitation to"),
        (JOINED, "joined as"),
        (ROLE_CHANGED, "changed the role of"),
        (EXTRA_GIVEN, "gave extra permissions to"),
        (EXTRA_REMOVED, "took back extra permissions from"),
        (SUSPENDED, "suspended"),
        (REACTIVATED, "reactivated"),
        (REMOVED, "removed"),
        (ROLE_CREATED, "created the role"),
        (ROLE_EDITED, "changed the role"),
        (ROLE_DELETED, "deleted the role"),
    )
