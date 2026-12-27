import json
from collections.abc import Callable
from datetime import date

import pytest
from django.contrib.auth import get_user_model
from django.db.models import Model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from movie_tracker.media.metadata.models import EpisodeMetadata, MovieMetadata, ShowMetadata
from movie_tracker.users.models import User as UserModel
from tests.factories import UserFactory
from tests.utils import read_resource_content

User: type[UserModel | Model] = get_user_model()


@pytest.fixture
def staff_user() -> UserModel:
    return UserFactory.create(is_staff=True)


@pytest.fixture
def default_user() -> UserModel:
    return UserFactory.create()


@pytest.fixture
def create_token() -> Callable[[UserModel], dict[str, str]]:
    def _create_token(user: UserModel):
        refresh = RefreshToken.for_user(user)

        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }

    return _create_token


@pytest.fixture
def staff_user_token(create_token, staff_user) -> dict[str, str]:
    return create_token(staff_user)


@pytest.fixture
def default_user_token(create_token, default_user) -> dict[str, str]:
    return create_token(default_user)


@pytest.fixture
def api_client() -> APIClient:
    """Unauthorized API Client"""
    return APIClient()


@pytest.fixture
def client(default_user_token) -> APIClient:
    """Authorized API Client with Movie Tracker User"""
    api_client = APIClient()
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {default_user_token['access']}")
    return api_client


@pytest.fixture
def client_as_staff_user(staff_user_token) -> APIClient:
    """Authorized API Client with Django Staff User"""
    api_client = APIClient()
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {staff_user_token['access']}")
    return api_client


@pytest.fixture
def sample_movie_search_response_json() -> str:
    return read_resource_content("omdb/movie_search_response.json")


@pytest.fixture
def sample_tv_search_response_json() -> str:
    return read_resource_content("omdb/show_search_response.json")


@pytest.fixture
def sample_movie_get_response_json() -> str:
    return read_resource_content("omdb/movie_get_response.json")


@pytest.fixture
def sample_tv_get_response_json() -> str:
    return read_resource_content("omdb/show_get_response.json")


@pytest.fixture
def sample_episode_get_response_json() -> str:
    return read_resource_content("omdb/episode_get_response.json")


@pytest.fixture
def sample_episodes_get_response_json() -> str:
    return read_resource_content("omdb/episodes_get_response.json")


@pytest.fixture
def sample_episodes_get_response_first_episode() -> str:
    return read_resource_content("omdb/episodes_get_response_first_episode_only.json")


@pytest.fixture
def sample_empty_response() -> str:
    return json.dumps({"Response": "False"})


@pytest.fixture
def movie_the_departed() -> MovieMetadata:
    return MovieMetadata(
        title="The Departed",
        imdb_id="tt0407887",
        url="https://www.imdb.com/title/tt0407887",
        year_start=2006,
        dvd=date(2007, 2, 13),
    )


@pytest.fixture
def tv_show_silicon_valley() -> ShowMetadata:
    return ShowMetadata(
        title="Silicon Valley",
        imdb_id="tt2575988",
        url="https://www.imdb.com/title/tt2575988",
        year_start=2014,
        year_end=2019,
        total_seasons=6,
    )


@pytest.fixture
def tv_episode_silicon_valley() -> EpisodeMetadata:
    return EpisodeMetadata(
        title="Artificial Lack of Intelligence",
        imdb_id="tt8270792",
        url="https://www.imdb.com/title/tt8270792",
        year_start=2019,
        season=6,
        episode=1,
    )
