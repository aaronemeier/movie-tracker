from collections import OrderedDict

import factory
import pytest
from django.conf import settings

from movie_tracker.users.serializers import UserSerializer
from tests.factories import DEFAULT_PASSWORD, UserFactory


class TestUserSerializer:
    def test_serialize(self) -> None:
        user = UserFactory.build()
        serializer = UserSerializer(user)

        assert OrderedDict(serializer.data) == OrderedDict(
            {
                "username": user.username,
                "email": user.email,
                "language": user.language,
                "send_notifications": user.send_notifications,
                "send_daily_notifications": user.send_daily_notifications,
                "calendar_enabled": user.calendar_enabled,
                "calendar_url": f"{settings.APP_BACKEND_URL}calendar/{user.calendar_uuid}/calendar.ics",
                "plex_watchlist_rss_url": user.plex_watchlist_rss_url,
                "is_superuser": user.is_superuser,
            }
        )

    @pytest.mark.django_db
    def test_deserialize(self) -> None:
        data = factory.build(dict, password=DEFAULT_PASSWORD, FACTORY_CLASS=UserFactory)

        serializer = UserSerializer(data=data)

        assert serializer.is_valid()
        assert not serializer.errors

    @pytest.mark.django_db
    def test_update_disabling_calendar_should_regenerate_uuid(self) -> None:
        user = UserFactory.create(calendar_enabled=True)
        old_uuid = user.calendar_uuid
        serializer = UserSerializer(user, data={"calendar_enabled": False}, partial=True)
        serializer.is_valid(raise_exception=True)

        serializer.update(user, serializer.validated_data)

        user.refresh_from_db()
        assert not user.calendar_enabled
        assert user.calendar_uuid != old_uuid
