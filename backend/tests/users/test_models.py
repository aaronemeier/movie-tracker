import pytest
from django.conf import settings

from tests.factories import UserFactory


class TestUser:
    @pytest.mark.django_db
    def test_delete(self) -> None:
        user = UserFactory.create()

        user.delete()

        user.refresh_from_db()
        assert not user.is_active

    def test_calendar_url(self) -> None:
        user = UserFactory.build(calendar_enabled=True)

        assert user.calendar_url == f"{settings.APP_BACKEND_URL}calendar/{user.calendar_uuid}/calendar.ics"
