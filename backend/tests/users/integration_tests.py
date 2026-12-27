from collections import OrderedDict
from datetime import datetime, timedelta

import pytest
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from rest_framework import status

from movie_tracker.users import utils
from tests.factories import DEFAULT_PASSWORD, UserFactory

User = get_user_model()

pytestmark = pytest.mark.django_db


def test_get_users_list_normal(client, default_user) -> None:
    UserFactory.create_batch(5)
    url = reverse("movie_tracker:users:list-create")

    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 1
    assert OrderedDict(response.data["results"][0]) == OrderedDict(
        {
            "username": default_user.username,
            "email": default_user.email,
            "language": default_user.language,
            "send_notifications": default_user.send_notifications,
            "send_daily_notifications": default_user.send_daily_notifications,
            "calendar_enabled": default_user.calendar_enabled,
            "calendar_url": f"{settings.APP_BACKEND_URL}calendar/{default_user.calendar_uuid}/calendar.ics",
            "plex_watchlist_rss_url": default_user.plex_watchlist_rss_url,
            "is_superuser": default_user.is_superuser,
        }
    )


@pytest.mark.parametrize(
    ("test_client", "expected_status_code", "expected_results_count"),
    (
        ("api_client", status.HTTP_401_UNAUTHORIZED, 0),
        ("client", status.HTTP_200_OK, 1),
        ("client_as_staff_user", status.HTTP_200_OK, 6),
    ),
)
def test_get_users_list_verify_permissions(test_client, expected_status_code, expected_results_count, request) -> None:
    UserFactory.create_batch(5)
    client = request.getfixturevalue(test_client)
    url = reverse("movie_tracker:users:list-create")

    # noinspection PyTestUnpassedFixture
    response = client.get(url)

    assert response.status_code == expected_status_code
    if expected_results_count > 0:
        assert User.objects.count() == 6
        assert len(response.data["results"]) == expected_results_count
    else:
        assert User.objects.count() == 5
        assert response.json()["errors"] == [
            {"code": "not_authenticated", "message": "Authentication credentials were not provided."}
        ]


def test_post_users_create_minimal_input(api_client, mailoutbox) -> None:
    example_user = UserFactory.build()
    payload = {
        "email": example_user.email,
        "password": example_user.password,
        "language": "en",
    }
    url = reverse("movie_tracker:users:list-create")

    response = api_client.post(url, data=payload)

    assert response.status_code == status.HTTP_201_CREATED
    user = User.objects.get(email=example_user.email)
    assert response.data == {"username": user.username, "email": example_user.email, "language": "en"}
    assert mailoutbox[0].subject == "Movie Tracker - Account activation"
    assert not user.is_active


def test_post_users_create_email_already_exists(api_client, default_user, mailoutbox) -> None:
    data = {
        "email": default_user.email.upper(),
        "password": "Password1234!",
        "language": "de",
    }
    url = reverse("movie_tracker:users:list-create")

    response = api_client.post(path=url, data=data)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["errors"] == [
        {
            "message": "Email is already used",
            "code": "email_already_used",
        }
    ]
    assert len(mailoutbox) == 0


def test_get_users_me(client, default_user) -> None:
    url = reverse("movie_tracker:users:me")

    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert OrderedDict(response.data) == OrderedDict(
        {
            "username": default_user.username,
            "email": default_user.email,
            "language": default_user.language,
            "send_notifications": default_user.send_notifications,
            "send_daily_notifications": default_user.send_daily_notifications,
            "calendar_enabled": default_user.calendar_enabled,
            "calendar_url": f"{settings.APP_BACKEND_URL}calendar/{default_user.calendar_uuid}/calendar.ics",
            "plex_watchlist_rss_url": default_user.plex_watchlist_rss_url,
            "is_superuser": default_user.is_superuser,
        }
    )


@pytest.mark.parametrize(
    ("test_client", "expected_status_code"),
    (
        ("api_client", status.HTTP_401_UNAUTHORIZED),
        ("client", status.HTTP_200_OK),
        ("client_as_staff_user", status.HTTP_200_OK),
    ),
)
def test_get_users_me_verify_permissions(test_client, expected_status_code, request, default_user) -> None:
    client = request.getfixturevalue(test_client)
    url = reverse("movie_tracker:users:me")

    # noinspection PyTestUnpassedFixture
    response = client.get(url)

    assert response.status_code == expected_status_code


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("language", settings.LANGUAGES[0][0]),
        ("send_notifications", False),
        ("send_daily_notifications", True),
        ("calendar_enabled", True),
        ("plex_watchlist_rss_url", "https://rss.plex.tv/00000000-0000-0000-0000-000000000000"),
    ],
)
def test_put_users_me(field, value, client, default_user, mailoutbox) -> None:
    payload = {
        "username": default_user.username,
        "email": default_user.email,
        "language": default_user.language,
        "send_notifications": default_user.send_notifications,
        "send_daily_notifications": default_user.send_daily_notifications,
        "calendar_enabled": default_user.calendar_enabled,
        "plex_watchlist_rss_url": default_user.plex_watchlist_rss_url,
        "is_superuser": default_user.is_superuser,
    } | {field: value}
    url = reverse("movie_tracker:users:me")

    response = client.put(path=url, data=payload)

    assert response.status_code == status.HTTP_200_OK
    expected_data = payload | {
        "calendar_url": f"{settings.APP_BACKEND_URL}calendar/{default_user.calendar_uuid}/calendar.ics",
    }
    assert OrderedDict(sorted(response.data.items())) == OrderedDict(sorted(expected_data.items()))
    assert len(mailoutbox) == 0


def test_put_users_me_username_should_not_be_changeable(client, default_user) -> None:
    payload = {
        "username": f"{default_user.username}-new",
    }
    url = reverse("movie_tracker:users:me")

    response = client.put(path=url, data=payload)

    assert response.data["username"] == default_user.username


@pytest.mark.parametrize(
    ("field", "value"),
    [
        (
            "language",
            "xx",
        ),
        ("send_notifications", -1),
    ],
)
def test_put_users_me_invalid_input(field, value, client, default_user, mailoutbox) -> None:
    payload = {
        "username": default_user.username,
        "email": default_user.email,
        "language": default_user.language,
        "send_notifications": default_user.send_notifications,
        "send_daily_notifications": default_user.send_daily_notifications,
        "calendar_enabled": default_user.calendar_enabled,
    } | {field: value}
    url = reverse("movie_tracker:users:me")

    response = client.put(path=url, data=payload)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert len(mailoutbox) == 0


def test_delete_users_me(client, default_user) -> None:
    url = reverse("movie_tracker:users:me")

    response = client.delete(path=url)

    default_user.refresh_from_db()
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert default_user.is_active is False


def test_post_users_activate(api_client) -> None:
    user = UserFactory.create(is_active=False)
    uid = utils.encode_base64(user.pk)
    token = default_token_generator.make_token(user)
    payload = {
        "uid": uid,
        "token": token,
    }
    url = reverse("movie_tracker:users:activate")

    response = api_client.post(path=url, data=payload)

    user.refresh_from_db()
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert user.is_active


def test_post_users_activate_expired_token_is_no_longer_valid(api_client, time_machine) -> None:
    user = UserFactory.create(is_active=False)
    uid = utils.encode_base64(user.pk)
    token = default_token_generator.make_token(user)
    time_machine.move_to(datetime.now() + timedelta(seconds=settings.PASSWORD_RESET_TIMEOUT + 5))

    payload = {
        "uid": uid,
        "token": token,
    }
    url = reverse("movie_tracker:users:activate")

    response = api_client.post(path=url, data=payload)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["errors"] == [
        {
            "message": "Invalid token for given user.",
            "code": "invalid_token",
        }
    ]
    assert not user.is_active


def test_post_users_resend_activation(api_client, mailoutbox) -> None:
    user = UserFactory.create(is_active=False)
    payload = {
        "email": user.email,
    }
    url = reverse("movie_tracker:users:resend-activation")

    response = api_client.post(path=url, data=payload)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert mailoutbox[0].subject == "Movie Tracker - Account activation"


def test_update_password(client, faker, default_user, mailoutbox) -> None:
    new_password = f"{DEFAULT_PASSWORD}-{faker.word()}"
    payload = {
        "new_password": new_password,
        "current_password": DEFAULT_PASSWORD,
    }
    url = reverse("movie_tracker:users:update-password")

    response = client.post(path=url, data=payload)

    default_user.refresh_from_db()
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert mailoutbox[0].subject == "Movie Tracker - Your password has been successfully changed!"
    assert default_user.check_password(new_password)


def test_post_users_reset_password(client, mailoutbox) -> None:
    user = UserFactory.create()
    payload = {
        "email": user.email,
    }
    url = reverse("movie_tracker:users:reset-password")

    response = client.post(path=url, data=payload)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert mailoutbox[0].subject == "Movie Tracker - Password reset"


def test_post_users_confirm_password_reset(client, faker) -> None:
    user = UserFactory.create()
    uid = utils.encode_base64(user.pk)
    token = default_token_generator.make_token(user)
    new_password = f"{DEFAULT_PASSWORD}-{faker.word()}"
    payload = {
        "uid": uid,
        "token": token,
        "new_password": new_password,
    }
    url = reverse("movie_tracker:users:confirm-password-reset")

    response = client.post(path=url, data=payload)

    user.refresh_from_db()
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert user.check_password(new_password)


def test_post_users_update_email(client, default_user, mailoutbox) -> None:
    old_email = default_user.email
    new_email = f"new{default_user.email}"
    payload = {"current_password": DEFAULT_PASSWORD, "new_email": new_email}
    url = reverse("movie_tracker:users:update-email")

    response = client.post(path=url, data=payload)

    default_user.refresh_from_db()
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert mailoutbox[0].subject == "Movie Tracker - Email changed"
    assert default_user.email == old_email


def test_post_users_confirm_update_email(api_client, default_user) -> None:
    uid = utils.encode_base64(default_user.pk)
    token = default_token_generator.make_token(default_user)
    new_email = f"new{default_user.email}"
    payload = {"uid": uid, "token": token, "new_email": new_email}
    url = reverse("movie_tracker:users:confirm-email-update")

    response = api_client.post(path=url, data=payload)

    default_user.refresh_from_db()
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.data is None
    assert default_user.email == new_email


def test_post_users_sync_plex_watchlist_without_url(client, default_user) -> None:
    url = reverse("movie_tracker:users:sync-plex-watchlist")

    response = client.post(url)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_post_users_sync_plex_watchlist(client, default_user, mocker) -> None:
    default_user.plex_watchlist_rss_url = "https://rss.plex.tv/00000000-0000-0000-0000-000000000000"
    default_user.save()
    sync_task = mocker.patch("movie_tracker.users.viewsets.sync_plex_watchlist_task")
    url = reverse("movie_tracker:users:sync-plex-watchlist")

    response = client.post(url)

    assert response.status_code == status.HTTP_202_ACCEPTED
    sync_task.delay.assert_called_once_with(default_user.pk)


def test_post_users_sync_plex_watchlist_unauthenticated(api_client) -> None:
    url = reverse("movie_tracker:users:sync-plex-watchlist")

    response = api_client.post(url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
