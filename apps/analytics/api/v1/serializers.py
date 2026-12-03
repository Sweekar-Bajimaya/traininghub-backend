from rest_framework import serializers

from apps.analytics.constants import (
    BREAKDOWN_DEFAULT_LIMIT,
    BREAKDOWN_MAX_LIMIT,
    BREAKDOWNS,
    ReportPeriod,
    TrendInterval,
)
from apps.analytics.services import percent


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
    share = serializers.FloatField()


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
    page_views = serializers.IntegerField(allow_null=True)  # null until Phase 2


class PortalTrainingRowSerializer(serializers.Serializer):
    training = serializers.SerializerMethodField()
    enquiries = serializers.IntegerField()
    converted = serializers.IntegerField()
    conversion_rate = serializers.SerializerMethodField()
    views = serializers.SerializerMethodField()  # Phase 2 fills these two
    enquiry_rate = serializers.SerializerMethodField()

    def get_training(self, row):
        return {
            "id": row["training_id"],
            "slug": row["training__slug"],
            "title": row["training__title"],
        }

    def get_conversion_rate(self, row):
        return percent(row["converted"], row["enquiries"])

    def get_views(self, row):
        return None

    def get_enquiry_rate(self, row):
        return None
