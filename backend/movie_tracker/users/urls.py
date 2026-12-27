from django.urls import path

from . import viewsets

app_name = "users"

urlpatterns = [
    path(
        "",
        viewsets.UserViewSet.as_view({"get": "list", "post": "create"}),
        name="list-create",
    ),
    path("me/", viewsets.UserViewSet.as_view({"get": "me", "put": "me", "delete": "me"}), name="me"),
    path(
        "sync-plex-watchlist/",
        viewsets.UserViewSet.as_view({"post": "sync_plex_watchlist"}),
        name="sync-plex-watchlist",
    ),
    path("activate/", viewsets.UserViewSet.as_view({"post": "activate"}), name="activate"),
    path("resend-activation/", viewsets.UserViewSet.as_view({"post": "resend_activation"}), name="resend-activation"),
    path("update-password/", viewsets.UserViewSet.as_view({"post": "update_password"}), name="update-password"),
    path("reset-password/", viewsets.UserViewSet.as_view({"post": "reset_password"}), name="reset-password"),
    path(
        "confirm-password-reset/",
        viewsets.UserViewSet.as_view({"post": "reset_password_confirm"}),
        name="confirm-password-reset",
    ),
    path("update-email/", viewsets.UserViewSet.as_view({"post": "update_email"}), name="update-email"),
    path(
        "confirm-email-update/",
        viewsets.UserViewSet.as_view({"post": "update_email_confirm"}),
        name="confirm-email-update",
    ),
]
