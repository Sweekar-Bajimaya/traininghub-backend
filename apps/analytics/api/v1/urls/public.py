from django.urls import path

from apps.analytics.api.v1 import views

app_name = "analytics_public"

urlpatterns = [
    path("views/", views.TrainingViewsCreateViewset.as_view(), name="training-view")
]
