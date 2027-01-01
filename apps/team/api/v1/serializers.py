from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from apps.institutes.models import InstituteInvitation
from apps.team import services
from apps.team.models import Role, TeamLog

User = get_user_model()


class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.ListField(child=serializers.CharField())
    members_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Role
        fields = ("id", "name", "description", "permissions", "is_builtin", "members_count")
        read_only_fields = ("id", "is_builtin")

    def create(self, validated_data):
        return services.create_role(
            self.context["institute"], by=self.context["request"].user, **validated_data
        )

    def update(self, instance, validated_data):
        return services.update_role(
            instance, by=self.context["request"].user, **validated_data
        )


class RoleChoiceField(serializers.PrimaryKeyRelatedField):
    """A role of the caller's own team; any other id is a 400."""

    def get_queryset(self):
        return services.roles_of(self.context["institute"])


class RoleNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("id", "name")


class MemberSerializer(serializers.ModelSerializer):
    role = RoleNameSerializer(source="access_role", read_only=True)
    extra_permissions = serializers.SerializerMethodField()
    is_lead = serializers.BooleanField(source="is_team_lead", read_only=True)

    class Meta:
        model = User
        fields = (
            "id", "full_name", "email", "role", "extra_permissions", "is_lead", "is_active",
            "last_login",
        )

    def get_extra_permissions(self, obj):
        return services.extras_of(obj)


class MemberAccessSerializer(serializers.Serializer):
    role = RoleChoiceField(required=False)
    extra_permissions = serializers.ListField(child=serializers.CharField(), required=False)


class RoleDeleteSerializer(serializers.Serializer):
    move_to = RoleChoiceField(required=False)


class InvitationSerializer(serializers.ModelSerializer):
    """The token is never returned."""

    role = RoleChoiceField(source="access_role")
    is_expired = serializers.SerializerMethodField()

    class Meta:
        model = InstituteInvitation
        fields = ("id", "email", "role", "expires_at", "is_expired", "created_at")
        read_only_fields = ("id", "expires_at", "created_at")

    def get_is_expired(self, obj):
        return obj.expires_at < timezone.now()

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["role"] = RoleNameSerializer(instance.access_role).data
        return data

    def create(self, validated_data):
        return services.invite(
            self.context["institute"],
            email=validated_data["email"],
            role=validated_data["access_role"],
            by=self.context["request"].user,
        )


class InvitationPreviewSerializer(serializers.Serializer):
    """What the accept page shows before the person signs up."""

    email = serializers.EmailField()
    team_name = serializers.SerializerMethodField()
    is_admin = serializers.SerializerMethodField()
    role_name = serializers.CharField(source="access_role.name")
    role_description = serializers.CharField(source="access_role.description")
    invited_by = serializers.SerializerMethodField()

    def get_team_name(self, obj):
        return obj.institute.name if obj.institute else "Admin Team"

    def get_is_admin(self, obj):
        return obj.institute_id is None

    def get_invited_by(self, obj):
        return (obj.invited_by.full_name or obj.invited_by.email) if obj.invited_by else None


class AcceptInvitationSerializer(serializers.Serializer):
    token = serializers.CharField(write_only=True)
    full_name = serializers.CharField(max_length=150, write_only=True)
    password = serializers.CharField(write_only=True)

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        return services.accept_invitation(**validated_data)

    def to_representation(self, instance):
        return {"email": instance.email}


class TeamLogSerializer(serializers.ModelSerializer):
    by = serializers.SerializerMethodField()
    action_text = serializers.CharField(source="get_action_display")

    class Meta:
        model = TeamLog
        fields = ("id", "by", "action", "action_text", "detail", "created_at")

    def get_by(self, obj):
        return (obj.by.full_name or obj.by.email) if obj.by else None
