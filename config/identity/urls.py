# config/identity/urls.py

from __future__ import annotations

from django.urls import path

from .api_views import MeView, RegisterView, LoginView, LogoutView

app_name = "identity"

urlpatterns = [
    # Auth / текущий пользователь
    path("api/v1/auth/me/", MeView.as_view(), name="auth-me"),

    # Регистрация
    path("api/v1/auth/register/", RegisterView.as_view(), name="auth-register"),

    # JWT login/logout
    path("api/v1/auth/login/", LoginView.as_view(), name="auth-login"),
    path("api/v1/auth/logout/", LogoutView.as_view(), name="auth-logout"),
]
