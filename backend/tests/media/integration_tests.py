import datetime

import pytest
from django.conf import settings
from django.utils import timezone
from icalendar import Calendar
from icalendar.prop import vText
from rest_framework import status
from rest_framework.reverse import reverse

from movie_tracker.media.choices import MediaSearchType
from movie_tracker.media.models import Subscription
from tests.factories import (
    MediaItemEpisodeFactory,
    MediaItemEpisodeUnreleasedFactory,
    MediaItemMovieBaseFactory,
    MediaItemMovieFactory,
    MediaItemMovieUnreleasedFactory,
    MediaItemShowFactory,
    SubscriptionFactory,
    UserFactory,
)
from tests.utils import url_with_querystring

pytestmark = pytest.mark.django_db


def test_get_media_list(client, default_user) -> None:
    released_movie = MediaItemMovieFactory.create()
    SubscriptionFactory.create(user=default_user, media=released_movie)
    released_episode = MediaItemEpisodeFactory.create()
    SubscriptionFactory.create(user=default_user, media=released_episode.show)
    unreleased_movie = MediaItemMovieUnreleasedFactory.create()
    SubscriptionFactory.create(user=default_user, media=unreleased_movie)
    unreleased_episode = MediaItemEpisodeUnreleasedFactory.create()
    SubscriptionFactory.create(user=default_user, media=unreleased_episode.show)

    url = reverse("movie_tracker:media:list")

    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 2, "Should return all unreleased media items that have subscriptions"
    assert response.data["results"][0]["imdb_id"] == unreleased_episode.show.imdb_id
    assert response.data["results"][1]["imdb_id"] == unreleased_movie.imdb_id


def test_get_media_list_should_not_show_hidden_items(client, default_user) -> None:
    released_movie = MediaItemMovieFactory.create(hidden=True)
    SubscriptionFactory.create(user=default_user, media=released_movie)

    url = reverse("movie_tracker:media:list")

    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 0


@pytest.mark.parametrize(
    ("test_client", "expected_status_code", "expected_results_count"),
    (
        ("api_client", status.HTTP_200_OK, 1),
        ("client", status.HTTP_200_OK, 1),
        ("client_as_staff_user", status.HTTP_200_OK, 1),
    ),
)
def test_get_media_list_verify_permissions(
    test_client, expected_status_code, expected_results_count, request, default_user
) -> None:
    unreleased_movie = MediaItemMovieUnreleasedFactory.create()
    SubscriptionFactory.create(user=default_user, media=unreleased_movie)
    client = request.getfixturevalue(test_client)
    url = reverse("movie_tracker:media:list")

    # noinspection PyTestUnpassedFixture
    response = client.get(url)

    assert response.status_code == expected_status_code
    assert len(response.data["results"]) == expected_results_count


def test_get_media_detail(client) -> None:
    movie = MediaItemMovieFactory.create()
    url = reverse("movie_tracker:media:detail", kwargs={"pk": movie.imdb_id})

    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.data["imdb_id"] == movie.imdb_id


@pytest.mark.parametrize(
    ("test_client", "expected_status_code"),
    (
        ("api_client", status.HTTP_200_OK),
        ("client", status.HTTP_200_OK),
        ("client_as_staff_user", status.HTTP_200_OK),
    ),
)
def test_get_media_detail_verify_permissions(test_client, expected_status_code, request) -> None:
    movie = MediaItemMovieFactory.create()
    client = request.getfixturevalue(test_client)
    url = reverse("movie_tracker:media:detail", kwargs={"pk": movie.imdb_id})

    # noinspection PyTestUnpassedFixture
    response = client.get(url)

    assert response.status_code == expected_status_code
    assert response.data["imdb_id"] == movie.imdb_id


@pytest.fixture
def mock_movie_search_results(
    requests_mock,
    sample_movie_search_response_json,
    sample_tv_search_response_json,
    sample_movie_get_response_json,
    sample_empty_response,
    sample_tv_get_response_json,
    sample_episode_get_response_json,
) -> None:
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&s=The+Departed+2006&page=1&type=movie",
        text=sample_movie_search_response_json,
    )
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&s=The+Departed+2006&page=1&type=series",
        text=sample_empty_response,
    )

    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&s=Silicon+Valley+2014&page=1&type=series",
        text=sample_tv_search_response_json,
    )
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i=tt0407887&plot=full&tomatoes=true",
        text=sample_movie_get_response_json,
    )

    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i=tt2575988&plot=full&tomatoes=true",
        text=sample_tv_get_response_json,
    )
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i=tt8270792&plot=full&tomatoes=true",
        text=sample_movie_get_response_json,
    )


@pytest.mark.parametrize(
    ("query", "media_type", "expected_results"),
    (
        [
            ("The Departed 2006", MediaSearchType.ALL, 1),
            ("The Departed 2006", MediaSearchType.MOVIE, 1),
            ("Silicon Valley 2014", MediaSearchType.SHOW, 1),
            ("tt0407887", MediaSearchType.IMDB, 1),  # Movie "The Departed"
            ("tt2575988", MediaSearchType.IMDB, 1),  # Show "Silicon Valley"
            ("tt8270792", MediaSearchType.IMDB, 1),  # Episode "S06E01 - Artificial Lack of Intelligence"
        ]
    ),
)
def test_post_media_search(query, media_type, expected_results, api_client, mock_movie_search_results) -> None:
    payload = {"query": query, "media_type": media_type, "page": 1}
    url = reverse("movie_tracker:media:search")

    response = api_client.post(url, data=payload)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == expected_results


@pytest.mark.parametrize(
    ("test_name", "payload", "expected_field", "expected_code"),
    (
        ("query_escape", {"query": r"'test'", "media_type": MediaSearchType.ALL, "page": 1}, "query", "invalid"),
        ("invalid_page_number", {"query": "test", "media_type": MediaSearchType.ALL, "page": -1}, "page", "min_value"),
        (
            "url_encoded_query_escape",
            {"query": r"%22test%22", "media_type": MediaSearchType.ALL, "page": 1},
            "query",
            "invalid",
        ),
        (
            "invalid_imdb_id",
            {"query": "NotAnIMBDId0407887", "media_type": MediaSearchType.IMDB, "page": 1},
            "query",
            "invalid_imdb_id",
        ),
    ),
)
def test_post_media_search_invalid_input(test_name, payload, expected_field, expected_code, api_client) -> None:
    url = reverse("movie_tracker:media:search")

    response = api_client.post(url, data=payload)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["errors"][expected_field][0]["code"] == expected_code


@pytest.mark.parametrize(
    ("test_client", "expected_status_code", "expected_results_count"),
    (
        ("api_client", status.HTTP_401_UNAUTHORIZED, 0),
        ("client", status.HTTP_200_OK, 3),
        ("client_as_staff_user", status.HTTP_200_OK, 0),
    ),
)
def test_get_media_subscription_list_verify_permissions(
    test_client, expected_status_code, expected_results_count, request, default_user
) -> None:
    movie = MediaItemMovieFactory.create()
    show = MediaItemShowFactory.create()
    unreleased_movie = MediaItemMovieUnreleasedFactory.create()
    SubscriptionFactory.create(user=default_user, media=movie)
    SubscriptionFactory.create(user=default_user, media=show)
    SubscriptionFactory.create(user=default_user, media=unreleased_movie)
    client = request.getfixturevalue(test_client)
    url = reverse("movie_tracker:media:subscription-list-create")

    # noinspection PyTestUnpassedFixture
    response = client.get(url)

    assert response.status_code == expected_status_code
    assert len(response.data.get("results", [])) == expected_results_count


@pytest.mark.parametrize(
    ("url_query_parameters", "expected_result"),
    (
        ({"ordering": "-media__title"}, "The Dark Knight"),
        ({"ordering": "media__title"}, "Silicon Valley"),
        ({"search": "Dark"}, "The Dark Knight"),
        ({"search": "Silicon"}, "Silicon Valley"),
    ),
)
def test_get_media_subscription_list_filtering(url_query_parameters, expected_result, client, default_user) -> None:
    movie = MediaItemMovieFactory.create()
    show = MediaItemShowFactory.create()
    SubscriptionFactory.create(user=default_user, media=movie)
    SubscriptionFactory.create(user=default_user, media=show)
    params = {"page": 1, "page_size": 1} | url_query_parameters
    url = url_with_querystring(reverse("movie_tracker:media:subscription-list-create"), **params)
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 1
    assert response.data["results"][0]["media_info"]["title"] == expected_result


@pytest.mark.parametrize(
    ("test_client", "expected_status_code"),
    (
        ("api_client", status.HTTP_401_UNAUTHORIZED),
        ("client", status.HTTP_201_CREATED),
        ("client_as_staff_user", status.HTTP_201_CREATED),
    ),
)
def test_post_media_subscription_create_verify_permissions(
    test_client, expected_status_code, request, default_user
) -> None:
    url = reverse("movie_tracker:media:subscription-list-create")
    movie = MediaItemMovieFactory.create()
    payload = {"media": movie.imdb_id}
    client = request.getfixturevalue(test_client)

    # noinspection PyTestUnpassedFixture
    response = client.post(url, data=payload)

    assert response.status_code == expected_status_code


@pytest.mark.parametrize(
    ("test_name", "media_item"),
    (
        ("already_exists", "tt0407887"),
        ("media_item_not_fetched", "tt0407888"),
        ("empty", ""),
        ("none", None),
        ("invalid_id", "tt1239uh123"),
    ),
)
def test_post_media_subscription_create_invalid_input(test_name, media_item, client, default_user) -> None:
    movie = MediaItemMovieFactory.create()
    SubscriptionFactory.create(user=default_user, media=movie)
    url = reverse("movie_tracker:media:subscription-list-create")
    payload = {"media": media_item}
    response = client.post(url, data=payload)

    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.parametrize(
    ("test_client", "expected_status_code"),
    (
        ("api_client", status.HTTP_401_UNAUTHORIZED),
        ("client", status.HTTP_200_OK),
        ("client_as_staff_user", status.HTTP_404_NOT_FOUND),
    ),
)
def test_get_media_subscription_detail_verify_permissions(
    test_client, expected_status_code, request, default_user
) -> None:
    movie = MediaItemMovieFactory.create()
    subscription = SubscriptionFactory.create(user=default_user, media=movie)
    url = reverse("movie_tracker:media:subscription-detail", kwargs={"uuid": subscription.uuid})
    client = request.getfixturevalue(test_client)

    # noinspection PyTestUnpassedFixture
    response = client.get(url)

    assert response.status_code == expected_status_code


@pytest.mark.parametrize(
    ("test_client", "expected_status_code", "expected_deleted"),
    (
        ("api_client", status.HTTP_401_UNAUTHORIZED, False),
        ("client", status.HTTP_204_NO_CONTENT, True),
        ("client_as_staff_user", status.HTTP_404_NOT_FOUND, False),
    ),
)
def test_delete_subscription_detail_verify_permissions(
    test_client, expected_status_code, expected_deleted, request, default_user
) -> None:
    movie = MediaItemMovieFactory.create()
    subscription = SubscriptionFactory.create(user=default_user, media=movie)
    url = reverse("movie_tracker:media:subscription-detail", kwargs={"uuid": subscription.uuid})
    client = request.getfixturevalue(test_client)

    # noinspection PyTestUnpassedFixture
    response = client.delete(url)

    assert response.status_code == expected_status_code
    assert Subscription.objects.count() == 0 if expected_deleted else 1


@pytest.mark.parametrize(
    ("test_client", "expected_status_code", "expected_metadata_refreshed"),
    (
        ("api_client", status.HTTP_401_UNAUTHORIZED, False),
        ("client", status.HTTP_403_FORBIDDEN, False),
        ("client_as_staff_user", status.HTTP_204_NO_CONTENT, True),
    ),
)
def test_post_media_check_metadata_verify_permissions(
    test_client,
    expected_status_code,
    expected_metadata_refreshed,
    request,
    default_user,
    requests_mock,
    sample_movie_get_response_json,
) -> None:
    movie = MediaItemMovieBaseFactory.create()
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i={movie.imdb_id}&plot=full&tomatoes=true",
        text=sample_movie_get_response_json,
    )
    url = reverse("movie_tracker:media:check-metadata", kwargs={"imdb_id": movie.imdb_id})
    client = request.getfixturevalue(test_client)

    # noinspection PyTestUnpassedFixture
    response = client.post(url)

    assert response.status_code == expected_status_code
    if expected_metadata_refreshed:
        movie.refresh_from_db()
        assert movie.release_date == datetime.datetime(2006, 10, 6).date()
        assert (
            movie.plot == "An undercover cop and a mole in the police attempt to identify each"
            " other while infiltrating an Irish gang in South Boston."
        )


def test_get_media_calendar(api_client) -> None:
    user = UserFactory.create(calendar_enabled=True)
    movie = MediaItemMovieUnreleasedFactory.create()
    SubscriptionFactory.create(user=user, media=movie)

    response = api_client.get(user.calendar_url)

    calendar = Calendar.from_ical(response.content)
    assert calendar.get("PRODID") == f"-//{settings.APP_FRONTEND_DOMAIN}//{settings.APP_NAME}//EN"
    for component in calendar.walk():
        if component.name == "VEVENT":
            assert component.get("SUMMARY") == movie.title_formatted
            assert component.get("DTSTART").dt == movie.release_date.date()
            assert component.get("DTSTAMP").dt - timezone.now() < datetime.timedelta(seconds=60)
            assert component.get("DTEND") is None
            assert component.get("UID") == f"{settings.APP_FRONTEND_URL}title/tt1234567/"
            assert component.get("CATEGORIES").cats == [vText("")]
            assert component.get("DESCRIPTION") == movie.plot
            assert component.get("URL") == f"{settings.APP_FRONTEND_URL}title/tt1234567/"
