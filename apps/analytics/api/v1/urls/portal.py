from django.urls import path

from apps.analytics.api.v1 import views

app_name = "analytics_portal"

urlpatterns = [
    path(
        "summary/", views.PortalSummaryView.as_view(), name="portal-analytics-summary"
    ),
    path("trend/", views.PortalTrendView.as_view(), name="portal-analytics-trend"),
    path(
        "trainings/",
        views.PortalTrainingsView.as_view(),
        name="portal-analytics-trainings",
    ),
    path(
        "periods/", views.PortalPeriodsView.as_view(), name="portal-analytics-periods"
    ),
]
