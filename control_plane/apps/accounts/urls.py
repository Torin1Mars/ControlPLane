from django.urls import path
from ..accounts import views

urlpatterns = [
    path("status/", views.api_status, name="api-status"),
    path("register/", views.register, name="register"),
    path("login/", views.LoginView.as_view(), name="login"),

    path(
        "token/refresh/",
        views.RefreshTokenView.as_view(),
        name="token-refresh",
    ),
    path("logout/", views.LogoutView.as_view(), name="logout"),

    path("me/", views.current_user, name="current-user"),
]