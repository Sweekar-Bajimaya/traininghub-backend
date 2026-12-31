from django.urls import path

from apps.users.api.v1 import views

app_name = "users"

urlpatterns = [
    path("auth/login/", views.LoginView.as_view(), name="login"),
    path("auth/refresh/", views.RefreshView.as_view(), name="refresh"),
    path("auth/logout/", views.LogoutView.as_view(), name="logout"),
    path("auth/otp/send/", views.SendOTPView.as_view(), name="otp-send"),
    path("auth/otp/verify/", views.VerifyOTPView.as_view(), name="otp-verify"),
    path("auth/password/reset/", views.PasswordResetView.as_view(), name="password-reset"),
    path("me/", views.MeView.as_view(), name="me"),
    path("me/password/", views.PasswordChangeView.as_view(), name="me-password"),
    path("users/<int:pk>/status/", views.UserStatusView.as_view(), name="user-status"),
]
