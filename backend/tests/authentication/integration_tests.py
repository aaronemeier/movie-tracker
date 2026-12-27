from collections import OrderedDict

import jwt
import pytest
from django.conf import settings
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken
from rest_framework_simplejwt.tokens import RefreshToken, Token

from tests.factories import DEFAULT_PASSWORD

pytestmark = pytest.mark.django_db


def _decode_token(token: str) -> dict:
    return jwt.decode(token, settings.SIMPLE_JWT["SIGNING_KEY"], algorithms=["HS256"])  # type: ignore


def test_post_authentication_token_login(api_client, default_user) -> None:
    payload = {"username": default_user.username, "password": DEFAULT_PASSWORD}
    url = reverse("movie_tracker:authentication:token-login")

    response = api_client.post(url, payload)

    assert response.status_code == status.HTTP_200_OK
    for token_type in ("access", "refresh"):
        decoded = _decode_token(response.data[token_type])
        assert decoded["exp"] is not None
        assert decoded["iat"] is not None
        assert not decoded["is_superuser"]
        assert decoded["jti"] is not None
        assert decoded["token_type"] == token_type
        assert decoded["user_id"] == str(default_user.pk)
    assert OrderedDict(response.data["user"]) == OrderedDict(
        {
            "username": default_user.username,
            "email": default_user.email,
            "language": default_user.language,
            "send_notifications": default_user.send_notifications,
            "send_daily_notifications": default_user.send_daily_notifications,
            "calendar_enabled": False,
            "calendar_url": f"{settings.APP_BACKEND_URL}calendar/{default_user.calendar_uuid}/calendar.ics",
            "plex_watchlist_rss_url": "",
            "is_superuser": False,
        }
    )


def test_post_authentication_refresh_token(api_client, default_user, default_user_token) -> None:
    payload = {"refresh": default_user_token["refresh"]}
    url = reverse("movie_tracker:authentication:token-refresh")

    response = api_client.post(url, payload)

    assert response.status_code == status.HTTP_200_OK
    decoded = _decode_token(response.data["access"])
    assert decoded["token_type"] == "access"
    assert decoded["exp"] is not None
    assert decoded["iat"] is not None
    assert decoded["user_id"] == str(default_user.pk)


def test_post_authentication_refresh_token_blacklisted(api_client, default_user, default_user_token) -> None:
    token: Token = default_user_token["refresh"]  # type: ignore
    RefreshToken(token).blacklist()
    payload = {"refresh": default_user_token["refresh"]}
    url = reverse("movie_tracker:authentication:token-refresh")

    response = api_client.post(url, payload)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["errors"] == [
        {
            "message": "Token is blacklisted",
            "code": "token_not_valid",
        }
    ]


def test_post_authentication_token_logout(api_client, default_user, default_user_token) -> None:
    payload = {"token": default_user_token["refresh"]}
    url = reverse("movie_tracker:authentication:token-logout")

    response = api_client.post(url, payload)
    print(response.data)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert BlacklistedToken.objects.get(token__token=default_user_token["refresh"]).blacklisted_at is not None
