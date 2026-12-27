import datetime
import re

import pytest
from django.conf import settings
from django.utils import timezone, translation
from django.utils.formats import date_format
from rest_framework import status

from movie_tracker.media import tasks
from movie_tracker.media.choices import MediaType
from movie_tracker.media.models import MediaItem, Subscription
from movie_tracker.users.models import User as UserModel
from tests.factories import (
    MediaItemEpisodeFactory,
    MediaItemMovieFactory,
    MediaItemMovieUnreleasedFactory,
    MediaItemShowFactory,
    UserFactory,
)
from tests.utils import datetime_is_within_the_last_hour, read_resource_content

pytestmark = pytest.mark.django_db


@pytest.fixture
def mocked_omdapi_silicon_valley(
    requests_mock,
    sample_tv_get_response_json,
    sample_episode_get_response_json,
    sample_episodes_get_response_first_episode,
    sample_empty_response,
) -> None:
    # Mock Series, S06 Season and S06E01 Episode
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i=tt2575988&plot=full&tomatoes=true",
        text=sample_tv_get_response_json,
    )
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i=tt2575988&season=6",
        text=sample_episodes_get_response_first_episode,
    )
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i=tt8270792&plot=full&tomatoes=true",
        text=sample_episode_get_response_json,
    )

    # Mock empty responses for all other seasons Overview (1-5)
    requests_mock.get(
        url=re.compile(f"https://www.omdbapi.com/\\?apikey={settings.OMDB_API_KEY}&i=tt2575988&season=[1-5].*"),
        text=sample_empty_response,
    )
    # Mock the remaining episodes of season 6
    requests_mock.get(
        url=re.compile(
            rf"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}"
            rf"&i=(?!tt8270792|tt2575988).*&plot=full&tomatoes=true"
        ),
        text=sample_empty_response,
        status_code=status.HTTP_404_NOT_FOUND,
    )


@pytest.fixture
def user_with_activated_notifications(default_user) -> UserModel:
    default_user.send_notifications = True
    default_user.send_daily_notifications = True
    default_user.save()
    return default_user


def test_get_new_metadata(mocked_omdapi_silicon_valley) -> None:
    silicon_valley_show_imdb_id = "tt2575988"

    tasks.get_new_metadata.s(silicon_valley_show_imdb_id).apply()

    show = MediaItem.objects.get(imdb_id="tt2575988")

    assert show.imdb_id == silicon_valley_show_imdb_id
    assert datetime_is_within_the_last_hour(show.created_at)
    assert datetime_is_within_the_last_hour(show.updated_at)
    assert show.media_type == MediaType.SHOW
    assert show.title == "Silicon Valley"
    assert show.year_start == 2014
    assert show.year_end == 2019
    assert (
        show.image_url == "https://m.media-amazon.com/images/M/"
        "MV5BM2Q5YjNjZWMtYThmYy00N2ZjLWE2NDctNmZjMmZjYWE2NjEwXkEyXkFqcGdeQXVyMTAzMDM4MjM0._V1_SX300.jpg"
    )
    assert show.all_data_gathered is True
    assert show.release_date == datetime.date(2014, 4, 6)
    assert show.genre == "Comedy"
    assert show.director == ""
    assert show.writer == "John Altschuler, Mike Judge, Dave Krinsky"
    assert show.actors == "Thomas Middleditch, T.J. Miller, Josh Brener"
    assert (
        show.plot == "Follows the struggle of Richard Hendricks, "
        "a Silicon Valley engineer trying to build his own company called Pied Piper."
    )
    assert show.dvd_release_date is None
    assert show.total_seasons == 6

    episode = MediaItem.objects.get(imdb_id="tt8270792")
    assert episode.imdb_id == "tt8270792"
    assert datetime_is_within_the_last_hour(episode.created_at)
    assert datetime_is_within_the_last_hour(episode.updated_at)
    assert episode.media_type == MediaType.EPISODE
    assert episode.title == "Artificial Lack of Intelligence"


def test_get_new_metadata_with_missing_data(requests_mock, mocked_omdapi_silicon_valley) -> None:
    omdb_get_episode_response_missing_data = read_resource_content("omdb/episode_get_response_missing_data.json")
    omdb_get_show_response_missing_data = read_resource_content("../resources/omdb/show_get_response_missing_data.json")
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i=tt2575988&plot=full&tomatoes=true",
        text=omdb_get_show_response_missing_data,
    )
    requests_mock.get(
        url=f"https://www.omdbapi.com/?apikey={settings.OMDB_API_KEY}&i=tt8270792&plot=full&tomatoes=true",
        text=omdb_get_episode_response_missing_data,
    )

    silicon_valley_show_imdb_id = "tt2575988"
    silicon_valley_episode_imdb_id = "tt8270792"

    tasks.get_new_metadata.s(silicon_valley_show_imdb_id).apply()

    show = MediaItem.objects.get(imdb_id=silicon_valley_show_imdb_id)
    assert datetime_is_within_the_last_hour(show.created_at)
    assert datetime_is_within_the_last_hour(show.updated_at)
    assert show.media_type == MediaType.SHOW
    assert show.title == "Silicon Valley"
    assert show.all_data_gathered is True
    assert show.release_date is None
    assert show.genre == ""
    assert show.director == ""
    assert show.writer == ""
    assert show.actors == ""
    assert show.plot == ""
    assert show.dvd_release_date is None
    assert show.total_seasons == 6

    episode = MediaItem.objects.get(imdb_id=silicon_valley_episode_imdb_id)
    assert datetime_is_within_the_last_hour(show.created_at)
    assert datetime_is_within_the_last_hour(show.updated_at)
    assert episode.media_type == MediaType.EPISODE
    assert episode.title == "Artificial Lack of Intelligence"
    assert episode.all_data_gathered is True
    assert episode.release_date is None
    assert episode.genre == ""
    assert episode.director == ""
    assert episode.writer == ""
    assert episode.actors == ""
    assert episode.plot == ""
    assert episode.dvd_release_date is None
    assert episode.total_seasons is None


@pytest.mark.parametrize(
    ("test_name", "release_date"),
    [("future_release_date", timezone.now() + datetime.timedelta(days=2)), ("no_release_date", None)],
)
def test_check_unreleased(test_name, release_date, mocked_omdapi_silicon_valley, default_user) -> None:
    show = MediaItemShowFactory.create(release_date=release_date)
    episode = MediaItemEpisodeFactory.create(release_date=release_date, show=show)
    Subscription.objects.create(user=default_user, media=show)

    tasks.check_unreleased.s().apply()

    show.refresh_from_db()
    assert show.release_date == datetime.date(2014, 4, 6)

    episode.refresh_from_db()
    assert episode.release_date == datetime.date(2019, 10, 27)


@pytest.mark.parametrize("language_code", [language_code for language_code, _ in settings.LANGUAGES])
@pytest.mark.parametrize(
    ("notification_frequency", "last_notification", "expected_email_sent"),
    [
        # No notification sent yet -> Notification should be sent
        (
            "daily",
            None,
            True,
        ),
        (
            "weekly",
            None,
            True,
        ),
        # Notification sent within timeframe -> Notification should not be sent
        (
            "daily",
            timezone.now() - datetime.timedelta(hours=23, minutes=59),
            False,
        ),
        (
            "weekly",
            timezone.now() - datetime.timedelta(days=6, hours=23, minutes=59),
            False,
        ),
        # Notification sent before timeframe -> Notification should be sent
        (
            "daily",
            timezone.now() - datetime.timedelta(days=1, minutes=1),
            True,
        ),
        (
            "weekly",
            timezone.now() - datetime.timedelta(days=7, minutes=1),
            True,
        ),
    ],
)
def test_send_daily_release_mail(
    language_code,
    notification_frequency,
    last_notification,
    expected_email_sent,
    mailoutbox,
    user_with_activated_notifications,
) -> None:
    # Prepare user language and notifications
    user_with_activated_notifications.send_daily_notifications = notification_frequency == "daily"
    user_with_activated_notifications.language = language_code
    user_with_activated_notifications.save()

    # Prepare subscriptions
    movie = MediaItemMovieFactory.create()
    movie_subscription = Subscription.objects.create(
        user=user_with_activated_notifications, media=movie, created_at=movie.release_date - datetime.timedelta(days=1)
    )
    movie_subscription.created_at = movie.release_date - datetime.timedelta(days=1)
    movie_subscription.save(update_fields=["created_at"])

    unreleased_movie = MediaItemMovieUnreleasedFactory.create()
    unreleased_movie_subscription = Subscription.objects.create(
        user=user_with_activated_notifications,
        media=unreleased_movie,
    )

    show = MediaItemShowFactory.create(year_end=timezone.now().year)
    episode = MediaItemEpisodeFactory.create(show=show, release_date=timezone.now().date())
    show_subscription = Subscription.objects.create(
        user=user_with_activated_notifications,
        media=show,
    )
    show_subscription.created_at = show.release_date - datetime.timedelta(days=1)
    show_subscription.save(update_fields=["created_at"])

    # Set last notification
    if last_notification is not None:
        movie_subscription.last_notification_sent_at = last_notification
        movie_subscription.save(update_fields=["last_notification_sent_at"])
        show_subscription.last_notification_sent_at = last_notification
        show_subscription.save(update_fields=["last_notification_sent_at"])

    # Run it multiple times, to test if it would send duplicate emails
    for _ in range(3):
        tasks.send_release_emails.apply()

    if not expected_email_sent:
        assert len(mailoutbox) == 0
        return

    assert len(mailoutbox) == 1
    email = mailoutbox[0]
    translation.activate(language_code)
    if language_code == "de":
        assert email.subject == "Movie Tracker - Neue Veröffentlichungen"
        assert email.body == (
            "Gute Neuigkeiten! Die folgenden Filme von deiner Liste wurden kürzlich veröffentlicht:\n"
            "\n"
            f"- The Dark Knight (2008) - 9. September 2008 ({settings.APP_FRONTEND_URL}title/tt0407887/)\n"
            f"- Silicon Valley (2014) - S06E01 - {date_format(timezone.now().date(), use_l10n=True)} "
            f"({settings.APP_FRONTEND_URL}title/tt8270792/)\n"
            "\n"
            "\n"
            f"Liste verwalten: {settings.APP_FRONTEND_URL}watchlist/\n"
            "\n"
            "\n"
            "--\n"
            f"Movie Tracker · {settings.APP_SUPPORT_EMAIL}"
        )
    elif language_code == "en":
        assert email.subject == "Movie Tracker - New Releases"
        assert email.body == (
            "Good news! The following items on your list have recently been released:\n"
            "\n"
            f"- The Dark Knight (2008) - Sept. 9, 2008 ({settings.APP_FRONTEND_URL}title/tt0407887/)\n"
            f"- Silicon Valley (2014) - S06E01 - {date_format(timezone.now().date(), use_l10n=True)} "
            f"({settings.APP_FRONTEND_URL}title/tt8270792/)\n"
            "\n"
            "\n"
            f"Manage Watchlist: {settings.APP_FRONTEND_URL}watchlist/\n"
            "\n"
            "\n"
            "--\n"
            f"Movie Tracker · {settings.APP_SUPPORT_EMAIL}"
        )
    translation.deactivate()

    assert email.from_email == settings.DEFAULT_FROM_EMAIL
    assert list(email.to) == [user_with_activated_notifications.email]

    movie_subscription.refresh_from_db()
    assert datetime_is_within_the_last_hour(movie_subscription.last_notification_sent_at)
    assert movie_subscription.final_notification_sent is True
    assert movie_subscription.last_notification_sent_for == movie

    unreleased_movie_subscription.refresh_from_db()
    assert unreleased_movie_subscription.last_notification_sent_at is None
    assert unreleased_movie_subscription.final_notification_sent is False
    assert unreleased_movie_subscription.last_notification_sent_for is None

    show_subscription.refresh_from_db()
    assert datetime_is_within_the_last_hour(show_subscription.last_notification_sent_at)
    assert show_subscription.final_notification_sent is False
    assert show_subscription.last_notification_sent_for == episode


@pytest.mark.parametrize(
    ("notification_frequency", "second_run"),
    [
        ("daily", datetime.datetime(2025, 12, 21, 5, 0, tzinfo=datetime.UTC)),
        ("weekly", datetime.datetime(2025, 12, 27, 5, 0, tzinfo=datetime.UTC)),
    ],
)
def test_send_release_mail_is_only_sent_once_for_movies(
    notification_frequency,
    second_run,
    mailoutbox,
    user_with_activated_notifications,
    time_machine,
) -> None:
    user_with_activated_notifications.send_daily_notifications = notification_frequency == "daily"
    user_with_activated_notifications.save()

    release_date = datetime.datetime(2025, 12, 19, tzinfo=datetime.UTC)
    time_machine.move_to(release_date + datetime.timedelta(hours=5))
    movie = MediaItemMovieFactory.create(year_start=2025, release_date=release_date.date(), dvd_release_date=None)
    movie_subscription = Subscription.objects.create(user=user_with_activated_notifications, media=movie)
    movie_subscription.created_at = release_date - datetime.timedelta(days=1)
    movie_subscription.save(update_fields=["created_at"])

    tasks.send_release_emails.apply()
    time_machine.move_to(second_run)
    tasks.send_release_emails.apply()

    assert len(mailoutbox) == 1
    assert movie.title in mailoutbox[0].body


def test_send_daily_release_mail_only_if_released_since_subscription_was_created(
    mailoutbox,
    user_with_activated_notifications,
) -> None:
    movie = MediaItemMovieFactory.create()
    Subscription.objects.create(
        user=user_with_activated_notifications,
        media=movie,
    )
    episode = MediaItemEpisodeFactory.create()
    Subscription.objects.create(
        user=user_with_activated_notifications,
        media=episode,
    )

    tasks.send_release_emails.apply()

    assert len(mailoutbox) == 0


PLEX_FEED_URL = "https://rss.plex.tv/00000000-0000-0000-0000-000000000000"


def _get_plex_rss_xml(items: list[tuple[str, str]]) -> str:
    item_xml = "".join(
        f'<item><category>{category}</category><title>Some Title</title><guid isPermaLink="false">{guid}</guid></item>'
        for category, guid in items
    )
    return f'<rss version="2.0"><channel><title>Plex Watchlist</title>{item_xml}</channel></rss>'


@pytest.fixture
def plex_user(default_user) -> UserModel:
    default_user.plex_watchlist_rss_url = PLEX_FEED_URL
    default_user.save()
    return default_user


def test_sync_plex_watchlist_creates_subscriptions(requests_mock, mocker, plex_user) -> None:
    movie = MediaItemMovieFactory.create()
    show = MediaItemShowFactory.create()
    requests_mock.get(
        url=PLEX_FEED_URL,
        text=_get_plex_rss_xml([("movie", f"imdb://{movie.imdb_id}"), ("show", "tvdb://143141")]),
    )
    mocker.patch("movie_tracker.media.tasks.map_tvdb_ids_to_imdb_ids", return_value={"143141": show.imdb_id})

    # Run twice to verify idempotency
    tasks.sync_plex_watchlist.s(plex_user.pk).apply()
    tasks.sync_plex_watchlist.s(plex_user.pk).apply()

    subscriptions = Subscription.objects.filter(user=plex_user)
    assert subscriptions.count() == 2
    assert set(subscriptions.values_list("media_id", flat=True)) == {movie.imdb_id, show.imdb_id}
    assert all(subscription.imported_from_plex for subscription in subscriptions)


def test_sync_plex_watchlist_fetches_missing_metadata(requests_mock, mocked_omdapi_silicon_valley, plex_user) -> None:
    requests_mock.get(url=PLEX_FEED_URL, text=_get_plex_rss_xml([("show", "imdb://tt2575988")]))

    tasks.sync_plex_watchlist.s(plex_user.pk).apply()

    show = MediaItem.objects.get(imdb_id="tt2575988")
    assert show.title == "Silicon Valley"
    assert Subscription.objects.filter(user=plex_user, media=show, imported_from_plex=True).exists()


def test_sync_plex_watchlist_deletes_removed_subscriptions(requests_mock, plex_user) -> None:
    removed_movie = MediaItemMovieFactory.create()
    manual_show = MediaItemShowFactory.create()
    new_movie = MediaItemMovieFactory.create(imdb_id="tt1375666", title="Inception", year_start=2010)
    Subscription.objects.create(user=plex_user, media=removed_movie, imported_from_plex=True)
    Subscription.objects.create(user=plex_user, media=manual_show)
    requests_mock.get(url=PLEX_FEED_URL, text=_get_plex_rss_xml([("movie", f"imdb://{new_movie.imdb_id}")]))

    tasks.sync_plex_watchlist.s(plex_user.pk).apply()

    assert not Subscription.objects.filter(user=plex_user, media=removed_movie).exists()
    assert Subscription.objects.filter(user=plex_user, media=manual_show, imported_from_plex=False).exists()
    assert Subscription.objects.filter(user=plex_user, media=new_movie, imported_from_plex=True).exists()


def test_sync_plex_watchlist_does_not_delete_on_mapping_failure(requests_mock, mocker, plex_user) -> None:
    movie = MediaItemMovieFactory.create()
    Subscription.objects.create(user=plex_user, media=movie, imported_from_plex=True)
    requests_mock.get(url=PLEX_FEED_URL, text=_get_plex_rss_xml([("show", "tvdb://999999")]))
    mocker.patch("movie_tracker.media.tasks.map_tvdb_ids_to_imdb_ids", return_value={"999999": None})

    tasks.sync_plex_watchlist.s(plex_user.pk).apply()

    assert Subscription.objects.filter(user=plex_user, media=movie, imported_from_plex=True).exists()


def test_sync_plex_watchlist_does_not_delete_on_fetch_failure(requests_mock, plex_user) -> None:
    movie = MediaItemMovieFactory.create()
    Subscription.objects.create(user=plex_user, media=movie, imported_from_plex=True)
    requests_mock.get(url=PLEX_FEED_URL, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

    tasks.sync_plex_watchlist.s(plex_user.pk).apply()

    assert Subscription.objects.filter(user=plex_user, media=movie, imported_from_plex=True).exists()


def test_sync_plex_watchlist_empty_feed_deletes_all_imported_subscriptions(requests_mock, plex_user) -> None:
    imported_movie = MediaItemMovieFactory.create()
    manual_show = MediaItemShowFactory.create()
    Subscription.objects.create(user=plex_user, media=imported_movie, imported_from_plex=True)
    Subscription.objects.create(user=plex_user, media=manual_show)
    requests_mock.get(url=PLEX_FEED_URL, text=_get_plex_rss_xml([]))

    tasks.sync_plex_watchlist.s(plex_user.pk).apply()

    assert not Subscription.objects.filter(user=plex_user, media=imported_movie).exists()
    assert Subscription.objects.filter(user=plex_user, media=manual_show).exists()


def test_sync_all_plex_watchlists_schedules_only_users_with_url(requests_mock, mocker, plex_user) -> None:
    UserFactory.create()
    sync_task = mocker.patch.object(tasks.sync_plex_watchlist, "s", wraps=tasks.sync_plex_watchlist.s)
    requests_mock.get(url=PLEX_FEED_URL, text=_get_plex_rss_xml([]))

    tasks.sync_all_plex_watchlists.s().apply()

    sync_task.assert_called_once_with(plex_user.pk)
