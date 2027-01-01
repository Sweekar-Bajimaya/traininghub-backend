from rest_framework.generics import ListAPIView, RetrieveAPIView

from apps.analytics import selectors
from apps.analytics.api.v1.serializers import (
    BreakdownQuerySerializer,
    BreakdownSerializer,
    PeriodOptionsSerializer,
    PortalSummarySerializer,
    PortalTrainingRowSerializer,
    TrainingViewSerializer,
    TrendQuerySerializer,
    TrendSerializer,
)
from apps.analytics.constants import ReportPeriod
from apps.app_key.api.v1.permissions import DistributedKeyAuthentication
from apps.common.viewsets import ActionAPIView
from apps.enquiries.models import Enquiry
from apps.team.permissions import HasInstitutePermission


def as_options(choices):
    return [{"value": value, "label": label} for value, label in choices]


class EnquiryReportMixin:
    """The rows every report reads: all enquiries for the admin, one institute's for the portal."""

    def get_enquiries(self):
        raise NotImplementedError


class TrendView(EnquiryReportMixin, RetrieveAPIView):
    serializer_class = TrendSerializer

    def get_object(self):
        query = TrendQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return selectors.enquiry_trend(self.get_enquiries(), **query.validated_data)


class BreakdownView(EnquiryReportMixin, RetrieveAPIView):
    serializer_class = BreakdownSerializer

    def get_object(self):
        query = BreakdownQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return selectors.breakdown(self.get_enquiries(), **query.validated_data)


class PeriodsView(RetrieveAPIView):
    serializer_class = PeriodOptionsSerializer

    def get_object(self):
        return {
            "default": ReportPeriod.DEFAULT,
            "options": as_options(ReportPeriod.CHOICES),
        }


class PortalAccess:
    """The caller's own institute only, so there is no way to read another institute's numbers."""

    permission_classes = [HasInstitutePermission]
    read_permission = "analytics.view"

    def get_enquiries(self):
        return Enquiry.objects.filter(
            institute_id=self.request.user.membership.institute_id
        )


class PortalSummaryView(PortalAccess, RetrieveAPIView):
    serializer_class = PortalSummarySerializer

    def get_object(self):
        return selectors.portal_summary(
            self.get_enquiries(), self.request.user.membership.institute_id
        )


class PortalTrendView(PortalAccess, TrendView):
    pass


class PortalPeriodsView(PortalAccess, PeriodsView):
    pass


class PortalTrainingsView(PortalAccess, ListAPIView):
    """Paged (limit / offset), most enquiries first."""

    serializer_class = PortalTrainingRowSerializer

    def get_queryset(self):
        return selectors.training_table(self.request.user.membership.institute_id)


class TrainingViewsCreateViewset(ActionAPIView):
    """The browser calls this once when a training page opens; it answers 200 with `counted`."""

    serializer_class = TrainingViewSerializer
    permission_classes = [DistributedKeyAuthentication]
    authentication_classes = []
    throttle_scope = "training_view"
