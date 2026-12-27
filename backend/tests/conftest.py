from collections.abc import Generator
from typing import Any

import pytest
from django.utils import translation
from testcontainers.postgres import PostgresContainer

pytest_plugins = [
    "tests.fixtures",
]


@pytest.fixture(scope="session")
def postgres_container() -> Generator[PostgresContainer]:
    with PostgresContainer("postgres:17") as postgres:
        yield postgres


@pytest.fixture(scope="session")
def django_db_setup(postgres_container, request) -> Generator[Any, Any]:
    from django.conf import settings  # noqa: PLC0415

    settings.DATABASES["default"]["ENGINE"] = "django.db.backends.postgresql"
    settings.DATABASES["default"]["NAME"] = postgres_container.dbname
    settings.DATABASES["default"]["USER"] = postgres_container.username
    settings.DATABASES["default"]["PASSWORD"] = postgres_container.password
    settings.DATABASES["default"]["HOST"] = postgres_container.get_container_host_ip()
    settings.DATABASES["default"]["PORT"] = postgres_container.get_exposed_port(5432)

    yield request.getfixturevalue("django_db_setup")


def pytest_collection_modifyitems(items: list[pytest.Item]):
    for item in items:
        if pytest.mark.django_db in item.own_markers:
            item.add_marker(pytest.mark.integration)
        else:
            item.add_marker(pytest.mark.unit)


@pytest.fixture(autouse=True)
def use_english_translations_settings() -> None:
    # Use English language for testing
    translation.activate("en")


@pytest.fixture(autouse=True)
def media_storage(settings, tmpdir) -> None:
    settings.MEDIA_ROOT = tmpdir.strpath


@pytest.fixture(autouse=True)
def disable_external_requests_per_default(requests_mock) -> None:
    pass
