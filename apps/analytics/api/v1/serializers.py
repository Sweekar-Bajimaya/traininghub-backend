from rest_framework import serializers
from rest_framework.throttling import BaseThrottle

from apps.analytics import services
from apps.analytics.constants import (
    BREAKDOWN_DEFAULT_LIMIT,
    BREAKDOWN_MAX_LIMIT,
    BREAKDOWNS,
    ReportPeriod,
    TrendInterval,
)
from apps.analytics.services import percent
from apps.institutes.constants import InstituteStatus
from apps.training.constants import TrainingStatus
from apps.training.models import Training


class TrendQuerySerializer(serializers.Serializer):
    period = serializers.ChoiceField(
        choices=ReportPeriod.CHOICES, default=ReportPeriod.DEFAULT
    )
    interval = serializers.ChoiceField(choices=TrendInterval.CHOICES, required=False)


class BreakdownQuerySerializer(serializers.Serializer):
    by = serializers.ChoiceField(choices=BREAKDOWNS)
    limit = serializers.IntegerField(
        min_value=1, max_value=BREAKDOWN_MAX_LIMIT, default=BREAKDOWN_DEFAULT_LIMIT
    )


class PeriodSerializer(serializers.Serializer):
    value = serializers.CharField()
    label = serializers.CharField()
    start = serializers.DateField()
    end = serializers.DateField()


class TrendBucketSerializer(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()
    count = serializers.IntegerField()
    partial = serializers.BooleanField()


class TrendSerializer(serializers.Serializer):
    period = PeriodSerializer()
    interval = serializers.CharField()
    total = serializers.IntegerField()
    peak = serializers.IntegerField()
    current = serializers.IntegerField()
    series = TrendBucketSerializer(many=True)


class BreakdownRowSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    count = serializers.IntegerField()


class BreakdownSerializer(serializers.Serializer):
    by = serializers.CharField()
    total = serializers.IntegerField()
    results = BreakdownRowSerializer(many=True)


class PeriodOptionsSerializer(serializers.Serializer):
    default = serializers.CharField()
    options = serializers.ListField(
        child=serializers.DictField(child=serializers.CharField())
    )


class StatusShareSerializer(serializers.Serializer):
    status = serializers.CharField()
    label = serializers.CharField()
    count = serializers.IntegerField()
    share = serializers.FloatField()


class PortalSummarySerializer(serializers.Serializer):
    total = serializers.IntegerField()
    converted = serializers.IntegerField()
    conversion_rate = serializers.FloatField(allow_null=True)
    by_status = StatusShareSerializer(many=True)
    page_views = serializers.IntegerField()  # all time, across the institute's approved trainings


class PortalTrainingRowSerializer(serializers.Serializer):
    # a row is a Training annotated by `selectors.training_table`, not a dict
    training = serializers.SerializerMethodField()
    enquiries = serializers.IntegerField(source="enquiry_count")
    converted = serializers.IntegerField(source="converted_count")
    conversion_rate = serializers.SerializerMethodField()
    views = serializers.IntegerField(source="view_count")
    enquiry_rate = serializers.SerializerMethodField()

    def get_training(self, row):
        return {"id": row.pk, "slug": row.slug, "title": row.title}

    def get_conversion_rate(self, row):
        return percent(row.converted_count, row.enquiry_count)

    def get_enquiry_rate(self, row):
        return percent(row.enquiry_count, row.view_count)


class TrainingViewSerializer(serializers.Serializer):
    training = serializers.SlugRelatedField(
        slug_field="slug",
        write_only=True,
        queryset=Training.objects.filter(
            status=TrainingStatus.APPROVED, institute__status=InstituteStatus.APPROVED
        ),
    )
    counted = serializers.BooleanField(read_only=True)

    def create(self, validated_data):
        request = self.context["request"]
        counted = services.record_view(
            validated_data["training"],
            ip=BaseThrottle().get_ident(request),
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
        )

        return {"counted": counted}
