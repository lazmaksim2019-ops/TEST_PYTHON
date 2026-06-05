from django.urls import path

from apps.users.views import (
    DeleteAccountView,
    LoginView,
    LogoutView,
    ProfileView,
    RegisterView,
)

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("me/", ProfileView.as_view(), name="profile"),
    path("me/delete/", DeleteAccountView.as_view(), name="profile-delete"),
]
