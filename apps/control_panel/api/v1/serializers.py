from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from apps.analytics.services import percent
from apps.common import services as common_services
from apps.common.api.v1.serializers import LocationInputSerializer
from apps.common.models.category import Category
from apps.common.serializers import (
    DynamicFieldsModelSerializer,
    DynamicFieldsSerializer,
)
from apps.common.validators import validate_pan_vat_number
from apps.control_panel import services
from apps.control_panel.api.v1.selectors import (
    REVIEW_QUEUE_DEFAULT_LIMIT,
    REVIEW_QUEUE_MAX_LIMIT,
)
from apps.enquiries.models import Enquiry
from apps.faq.api.v1.serializers import FAQSerializer
from apps.institutes.api.v1.serializers import (
    GalleryImageSerializer,
    InstituteCEOSerializer,
    InstituteContactSerializer,
    InstituteDocumentSerializer,
    InstituteLocationSerializer,
    InstituteSocialLinkSerializer,
)
from apps.institutes.constants import DocumentStatus, InstituteStatus
from apps.institutes.models import Institute, InstituteDocument, InstituteSocialLink
from apps.institutes.validators import validate_image_file
from apps.training.api.v1.serializers import (
    CoverSerializer,
    LearningOutcomeSerializer,
    PortalTrainingListSerializer,
    PortalTrainingSerializer,
    TrainingContentFields,
    TrainingModuleSerializer,
    TrainingSessionSerializer,
)
from apps.training.models import Training
from apps.users import services as user_services
from apps.users.api.v1.serializers import ProfileSerializer
from apps.users.constants import GRANTABLE_PERMISSIONS, SocialPlatform

User = get_user_model()


def admin_name(user):
    return (user.full_name or user.email) if user else None


class ReasonSerializer(DynamicFieldsSerializer):
    """The body of every review action that needs a reason (reject, request changes or info, suspend)."""

    reason = serializers.CharField()


# admins
class AdminSerializer(ProfileSerializer):
    """Admin serializer class for admin related work"""

    password = serializers.CharField(write_only=True, required=False)
    permissions = serializers.ListField(
        child=serializers.ChoiceField(choices=GRANTABLE_PERMISSIONS), required=False
    )

    class Meta(ProfileSerializer.Meta):
        fields = ProfileSerializer.Meta.fields + ("password", "is_active")
        read_only_fields = ("id", "role", "created_at", "last_login", "is_active")
        create_only_fields = ("email", "password")  # read-only after password creation
        extra_kwargs = {
            **ProfileSerializer.Meta.extra_kwargs,
            "email": {
                "validators": [
                    UniqueValidator(
                        queryset=User.objects.all(),
                        lookup="iexact",
                        message="A user with that email already exists.",
                    )
                ]
            },
        }

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["permissions"] = self.get_permissions(instance)
        return data

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate(self, attrs):
        if self.instance is None and "password" not in attrs:
            raise serializers.ValidationError({"password": "This field is required."})
        if self.instance is not None and "password" in attrs:
            raise serializers.ValidationError(
                {"password": "The password cannot be changed here."}
            )
        return attrs

    def create(self, validated_data):
        return user_services.create_admin(**validated_data)

    def update(self, instance, validated_data):
        return user_services.update_admin(instance, **validated_data)


# categories
class AdminCategorySerializer(DynamicFieldsModelSerializer):
    parent = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=Category.objects.filter(parent__isnull=True),
        required=False,
        allow_null=True,
    )
    parent_name = serializers.SerializerMethodField()
    # annotated by AdminCategoryViewSet: approved trainings of approved institutes in the category
    # (sub-categories included), and every enquiry that came for the category's trainings
    live_trainings_count = serializers.IntegerField(read_only=True)
    enquiries_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = (
            "id",
            "slug",
            "name",
            "parent",
            "parent_name",
            "icon",
            "hue",
            "is_active",
            "live_trainings_count",
            "enquiries_count",
            "created_at",
        )
        read_only_fields = ("id", "slug", "created_at")
        extra_kwargs = {
            "hue": {"max_value": 360}
        }  # the database constraint says the same

    def get_parent_name(self, obj):
        return obj.parent.name if obj.parent_id else None

    def validate(self, attrs):
        name = attrs.get("name", getattr(self.instance, "name", "")).strip()
        parent = attrs.get("parent", getattr(self.instance, "parent", None))
        clash = Category.objects.filter(name__iexact=name, parent=parent)
        if self.instance:
            clash = clash.exclude(pk=self.instance.pk)
        if clash.exists():
            raise serializers.ValidationError(
                {"name": "A category with this name already exists here."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("is_active", None)
        return common_services.create_category(**validated_data)

    def update(self, instance, validated_data):
        return common_services.update_category(instance, **validated_data)


# institutes
class AdminDocumentSerializer(DynamicFieldsModelSerializer):
    # the admin who uploaded it for institute, or null
    uploaded_by = serializers.SerializerMethodField()

    class Meta:
        model = InstituteDocument
        fields = (
            "id",
            "name",
            "status",
            "reason",
            "uploaded_by",
            "created_at",
        )  # never the file path or URL
        read_only_fields = ("id", "name", "reason", "created_at")

    def get_uploaded_by(self, obj):
        return admin_name(obj.uploaded_by)


class AdminDocumentUploadSerializer(InstituteDocumentSerializer):
    """POST `name` and `file` adds a document; PATCH `file` replaces a rejected one. The view gives
    `institute` to `save()` on a POST. Both answer with the document as the reviewer sees it."""

    def create(self, validated_data):
        return services.upload_document(by=self.request.user, **validated_data)

    def update(self, instance, validated_data):
        return services.replace_document(
            instance, by=self.request.user, file=validated_data["file"]
        )

    def to_representation(self, instance):
        return AdminDocumentSerializer(instance, context=self.context).data


class DocumentReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=(DocumentStatus.VERIFIED, DocumentStatus.REJECTED)
    )
    reason = serializers.CharField(required=False, allow_blank=True, max_length=1000)


# the review actions an admin can take, by the status they move the institute to
_INSTITUTE_ACTIONS = {
    InstituteStatus.PENDING: ["approve", "reject", "request_info"],
    InstituteStatus.APPROVED: ["suspend"],
    InstituteStatus.SUSPENDED: ["reinstate"],
    InstituteStatus.INFO_REQUESTED: ["resubmit"],
    InstituteStatus.REJECTED: ["resubmit"],
}


class AdminInstituteSerializer(DynamicFieldsModelSerializer):
    """Read-only view of an institute for the reviewer: what it gave at registration (locations,
    contact person) and what it added since, with every location, retired ones included."""

    documents = AdminDocumentSerializer(many=True, read_only=True)
    owner_email = serializers.SerializerMethodField()
    contact = InstituteContactSerializer(read_only=True, allow_null=True)
    ceo = InstituteCEOSerializer(read_only=True, allow_null=True)
    social_links = InstituteSocialLinkSerializer(many=True, read_only=True)
    locations = InstituteLocationSerializer(many=True, read_only=True)
    gallery = GalleryImageSerializer(many=True, read_only=True)
    available_actions = serializers.SerializerMethodField()
    trainings_count = serializers.IntegerField(
        read_only=True
    )  # all its trainings, any status

    class Meta:
        model = Institute
        fields = (
            "id",
            "slug",
            "name",
            "registration_number",
            "pan_vat_number",
            "type",
            "status",
            "status_reason",
            "established_year",
            "description",
            "logo",
            "cover_img",
            "gallery",
            "created_at",
            "owner_email",
            "contact",
            "ceo",
            "social_links",
            "locations",
            "documents",
            "available_actions",
            "trainings_count",
        )

    def get_owner_email(self, obj):
        owners = getattr(obj, "owner_members", [])  # prefetched by the admin viewset
        return owners[0].user.email if owners else None

    def get_available_actions(self, obj):
        return list(_INSTITUTE_ACTIONS.get(obj.status, []))


class AdminSocialLinkInputSerializer(serializers.Serializer):
    """A blank `url` removes the link. The website is sent in `contact`. An `other` link (TikTok,
    WhatsApp) needs its `label`."""

    platform = serializers.ChoiceField(
        choices=[
            choice
            for choice in SocialPlatform.CHOICES
            if choice[0] != SocialPlatform.WEBSITE
        ]
    )
    url = serializers.URLField(
        allow_blank=True,
        max_length=InstituteSocialLink._meta.get_field("url").max_length,
    )
    label = serializers.CharField(required=False, max_length=100)

    def validate(self, attrs):
        is_other = attrs["platform"] == SocialPlatform.OTHER
        if is_other != ("label" in attrs):
            raise serializers.ValidationError(
                {"label": "Send a label for an `other` link, and only for that."}
            )
        return attrs


class AdminInstituteEditSerializer(DynamicFieldsModelSerializer):
    """PATCH institutes/{slug}/: the text of the whole edit page, saved together. Images, gallery
    and documents have their own endpoints. The owner's login email is not editable."""

    contact = InstituteContactSerializer(required=False)
    main_location = LocationInputSerializer(required=False)
    ceo = InstituteCEOSerializer(required=False, exclude_fields=("photo",))
    social_links = AdminSocialLinkInputSerializer(many=True, required=False)

    class Meta:
        model = Institute
        fields = (
            "name",
            "type",
            "established_year",
            "description",
            "registration_number",
            "pan_vat_number",
            "contact",
            "main_location",
            "ceo",
            "social_links",
        )

    def validate_pan_vat_number(self, value):
        return validate_pan_vat_number(value)

    def validate_social_links(self, value):
        keys = [(link["platform"], link.get("label", "").lower()) for link in value]
        if len(keys) != len(set(keys)):
            raise serializers.ValidationError("Each platform can be sent only once.")
        return value

    def update(self, instance, validated_data):
        return services.edit_institute(instance, by=self.request.user, **validated_data)


class AdminInstituteImagesSerializer(DynamicFieldsSerializer):
    """PATCH institutes/{slug}/images/ (multipart): any of the three."""

    logo = serializers.ImageField(required=False, validators=[validate_image_file])
    cover_img = serializers.ImageField(required=False, validators=[validate_image_file])
    ceo_photo = serializers.ImageField(required=False, validators=[validate_image_file])

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("Send at least one image.")
        return attrs

    def update(self, instance, validated_data):
        return services.set_institute_images(
            instance, by=self.request.user, **validated_data
        )


class AdminGalleryImageSerializer(GalleryImageSerializer):
    """The view gives `institute` to `save()` on a POST."""

    def create(self, validated_data):
        return services.add_gallery_image(by=self.request.user, **validated_data)

    def update(self, instance, validated_data):
        return services.update_gallery_image(
            instance, by=self.request.user, **validated_data
        )


class AdminInstituteListSerializer(DynamicFieldsModelSerializer):
    """One row of the institutes list: only what the table shows (no documents, social links or
    CEO). Reads the annotations and prefetches set by AdminInstituteViewSet.get_queryset."""

    contact_person = serializers.CharField(
        source="contact.contact_person", read_only=True, default=None
    )
    contact_email = serializers.CharField(
        source="contact.contact_email", read_only=True, default=None
    )
    contact_phone = serializers.CharField(
        source="contact.contact_phone", read_only=True, default=None
    )
    city = serializers.SerializerMethodField()
    district = serializers.SerializerMethodField()
    province = serializers.SerializerMethodField()
    trainings_count = serializers.IntegerField(read_only=True)
    # documents waiting for review: new uploads, and rejected ones uploaded again
    pending_documents_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Institute
        fields = (
            "id",
            "slug",
            "name",
            "type",
            "status",
            "created_at",
            "contact_person",
            "contact_email",
            "contact_phone",
            "city",
            "district",
            "province",
            "trainings_count",
            "pending_documents_count",
        )

    def _main_location(self, obj):
        locations = list(obj.locations.all())  # prefetched: active ones, main first
        return locations[0].location if locations else None

    def get_city(self, obj):
        location = self._main_location(obj)
        return location.name if location else None

    def get_district(self, obj):
        location = self._main_location(obj)
        return location.district.name if location else None

    def get_province(self, obj):
        location = self._main_location(obj)
        return location.province.name if location else None


# trainings
class AdminTrainingFeaturedSerializer(DynamicFieldsSerializer):
    """The body of PATCH trainings/{slug}/: the one thing an admin changes on a training."""

    is_featured = serializers.BooleanField()

    def to_internal_value(self, data):
        extra = set(data) - set(self.fields)
        if extra:
            raise serializers.ValidationError(
                {key: "This field cannot be changed here." for key in sorted(extra)}
            )
        return super().to_internal_value(data)


class AdminTrainingListSerializer(PortalTrainingListSerializer):
    institute_name = serializers.CharField(source="institute.name", read_only=True)
    enquiries_count = serializers.IntegerField(
        read_only=True
    )  # annotated by the viewset
    added_by = serializers.SerializerMethodField()

    class Meta(PortalTrainingListSerializer.Meta):
        fields = PortalTrainingListSerializer.Meta.fields + (
            "institute_name",
            "is_featured",
            "enquiries_count",
            "added_by",
        )

    def get_added_by(self, obj):
        return admin_name(obj.created_by)


class AdminTrainingSerializer(TrainingContentFields, DynamicFieldsModelSerializer):
    """Read-only view of a whole training for the reviewer."""

    institute = serializers.SerializerMethodField()
    category = serializers.SerializerMethodField()
    sub_category = serializers.SerializerMethodField()
    venue = serializers.SerializerMethodField()
    sessions = TrainingSessionSerializer(many=True, read_only=True)
    modules = TrainingModuleSerializer(many=True, read_only=True)
    outcomes = LearningOutcomeSerializer(many=True, read_only=True)
    faqs = FAQSerializer(many=True, read_only=True)
    enquiries_count = serializers.IntegerField(
        read_only=True
    )  # annotated by the viewset
    added_by = serializers.SerializerMethodField()

    class Meta:
        model = Training
        fields = PortalTrainingSerializer.Meta.fields + (
            "institute",
            "is_featured",
            "enquiries_count",
            "added_by",
        )
        read_only_fields = fields

    def get_added_by(self, obj):
        return admin_name(obj.created_by)

    def get_institute(self, obj):
        return {
            "id": obj.institute_id,
            "slug": obj.institute.slug,
            "name": obj.institute.name,
            "status": obj.institute.status,
        }

    def get_category(self, obj):
        parent = obj.category.parent
        return {
            "id": obj.category_id,
            "slug": obj.category.slug,
            "name": obj.category.name,
            "parent": parent.name if parent else None,
        }

    def get_venue(self, obj):
        venue = getattr(obj, "venue", None)
        if venue is None:
            return None
        return {
            "municipality": venue.location.name if venue.location_id else None,
            "address": venue.address,
            "map_url": venue.map_url,
            "contact_phone": venue.contact_phone,
        }

    def get_sub_category(self, obj):
        if obj.category.parent_id is None:
            return None
        return {
            "id": obj.category_id,
            "slug": obj.category.slug,
            "name": obj.category.name,
        }


class AdminTrainingContentSerializer(PortalTrainingSerializer):
    """The institute portal's own training form, for an admin. `institute` (a slug, approved only) is
    chosen on create and never changes afterwards."""

    institute = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=Institute.objects.filter(status=InstituteStatus.APPROVED),
    )

    class Meta(PortalTrainingSerializer.Meta):
        fields = PortalTrainingSerializer.Meta.fields + ("institute",)

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            fields["institute"] = serializers.SlugRelatedField(
                slug_field="slug", read_only=True
            )
        return fields

    def create(self, validated_data):
        children = self._children(validated_data)
        return services.add_training(
            validated_data.pop("institute"),
            by=self.request.user,
            **children,
            **validated_data,
        )

    def update(self, instance, validated_data):
        children = self._children(validated_data)
        return services.edit_training(
            instance, by=self.request.user, **children, **validated_data
        )


class AdminTrainingCoverSerializer(CoverSerializer):
    def update(self, instance, validated_data):
        return services.set_training_cover(
            instance, validated_data["cover_image"], by=self.request.user
        )


class AdminEnquiryListSerializer(DynamicFieldsModelSerializer):
    """One row of the admin monitor. Read-only; no phone, email or message."""

    institute_name = serializers.CharField(source="institute.name", read_only=True)
    training_title = serializers.CharField(source="training.title", read_only=True)
    category = serializers.SerializerMethodField()

    class Meta:
        model = Enquiry
        fields = (
            "id",
            "name",
            "type",
            "status",
            "training_title",
            "institute_name",
            "category",
            "created_at",
        )
        read_only_fields = fields

    def get_category(self, obj):
        # Training.category is the leaf: a sub-category has a parent, a top-level one does not
        category = obj.training.category
        return (category.parent or category).name


class DashboardInstituteCountsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    pending = serializers.IntegerField()
    approved = serializers.IntegerField()


class DashboardTrainingCountsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    pending_review = serializers.IntegerField()
    approved = serializers.IntegerField()
    rejected = serializers.IntegerField()


class DashboardEnquiryCountsSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    new = serializers.IntegerField()
    converted = serializers.IntegerField()


class AdminDashboardSummarySerializer(serializers.Serializer):
    """The admin dashboard's counts. A section is left out (not null) when the caller lacks its
    permission: `institutes` needs `manage_institutes`, `trainings` `manage_trainings`, `enquiries`
    `manage_enquiries`."""

    institutes = DashboardInstituteCountsSerializer(required=False)
    trainings = DashboardTrainingCountsSerializer(required=False)
    enquiries = DashboardEnquiryCountsSerializer(required=False)


class ReviewQueueQuerySerializer(serializers.Serializer):
    limit = serializers.IntegerField(
        min_value=1,
        max_value=REVIEW_QUEUE_MAX_LIMIT,
        default=REVIEW_QUEUE_DEFAULT_LIMIT,
    )


class ReviewQueueItemSerializer(serializers.Serializer):
    type = serializers.CharField()  # INSTITUTE or TRAINING: where "Review" goes
    reason = serializers.CharField()
    slug = serializers.CharField()
    title = serializers.CharField()
    institute_name = serializers.CharField(allow_null=True)  # trainings only
    documents_count = serializers.IntegerField(allow_null=True)  # institutes only
    since = serializers.DateTimeField()


class ReviewQueueCountsSerializer(serializers.Serializer):
    """A kind is left out (not null) when the caller lacks its permission."""

    institutes = serializers.IntegerField(required=False)
    documents = serializers.IntegerField(required=False)
    trainings = serializers.IntegerField(required=False)


class AdminReviewQueueSerializer(serializers.Serializer):
    total = serializers.IntegerField()
    counts = ReviewQueueCountsSerializer()
    results = ReviewQueueItemSerializer(many=True)


# reports
class WeekSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    start = serializers.DateField()
    end = serializers.DateField()


class AdminReportSummarySerializer(serializers.Serializer):
    total = serializers.IntegerField()
    trainings_with_enquiries = serializers.IntegerField()
    converted = serializers.IntegerField()
    conversion_rate = serializers.FloatField(allow_null=True)
    this_week = WeekSerializer()
    last_week = WeekSerializer()
    change_percent = serializers.FloatField(allow_null=True)


class AdminInstituteConversionSerializer(serializers.Serializer):
    institute = serializers.SerializerMethodField()
    enquiries = serializers.IntegerField()
    contacted = serializers.IntegerField()
    converted = serializers.IntegerField()
    conversion_rate = serializers.SerializerMethodField()

    def get_institute(self, row):
        return {
            "id": row["institute_id"],
            "slug": row["institute__slug"],
            "name": row["institute__name"],
        }

    def get_conversion_rate(self, row):
        return percent(row["converted"], row["enquiries"])
