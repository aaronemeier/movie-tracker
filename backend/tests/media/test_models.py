from datetime import timedelta

import pytest
from django.utils import timezone

from movie_tracker.media.models import MediaItem
from tests.factories import MediaItemEpisodeFactory, MediaItemMovieFactory, MediaItemShowFactory


class TestMediaItem:
    def test_imdb_url(self) -> None:
        movie = MediaItemMovieFactory.build()
        assert movie.imdb_url == "https://www.imdb.com/title/tt0407887"

    @pytest.mark.parametrize(
        ("media_item", "expected_title_formatted"),
        (
            (MediaItemMovieFactory.build(), "The Dark Knight (2008)"),
            (MediaItemEpisodeFactory.build(), "Silicon Valley (2014) - S06E01"),
            (MediaItemShowFactory.build(), "Silicon Valley (2014)"),
        ),
    )
    def test_title_formatted(self, media_item, expected_title_formatted) -> None:
        assert media_item.title_formatted == expected_title_formatted

    @pytest.mark.django_db
    @pytest.mark.parametrize("sample", ("tv_show_silicon_valley", "movie_the_departed", "tv_episode_silicon_valley"))
    def test_create_or_update_from_metadata(self, sample, request) -> None:
        metadata = request.getfixturevalue(sample)
        media_item, created = MediaItem.update_or_create_from_metadata(metadata)

        assert created
        assert media_item.imdb_id == metadata.imdb_id
        assert media_item.title == metadata.title
        assert media_item.year_start == metadata.year_start
        assert media_item.year_end == metadata.year_end

    @pytest.mark.django_db
    def test_create_or_update_from_metadata_search_results(
        self, tv_show_silicon_valley, movie_the_departed, tv_episode_silicon_valley
    ) -> None:
        items = [tv_episode_silicon_valley, movie_the_departed, tv_episode_silicon_valley]
        created_items = MediaItem.bulk_create_from_metadata_list(items)

        assert len(created_items) == 3

    @pytest.mark.django_db
    @pytest.mark.parametrize(
        ("show_year_end", "episode_release_date", "expected"),
        (
            (None, None, False),
            (
                None,
                timezone.now().date() - timedelta(days=1 + MediaItem.GRACE_PERIOD_UNTIL_FULLY_RELEASED_IN_DAYS),
                False,
            ),
            (
                timezone.now().year,
                timezone.now().date()
                - timedelta(
                    days=MediaItem.GRACE_PERIOD_UNTIL_FULLY_RELEASED_IN_DAYS
                    - MediaItem.GRACE_PERIOD_UNTIL_FULLY_RELEASED_IN_DAYS
                ),
                False,
            ),
            (
                timezone.now().year,
                timezone.now().date() - timedelta(days=MediaItem.GRACE_PERIOD_UNTIL_FULLY_RELEASED_IN_DAYS),
                True,
            ),
        ),
    )
    def test_is_show_fully_released(self, show_year_end, episode_release_date, expected) -> None:
        show = MediaItemShowFactory.create(year_end=show_year_end)
        MediaItemEpisodeFactory.create(season=6, episode=20, release_date=episode_release_date, show=show)

        assert show.is_show_fully_released() == expected

    @pytest.mark.django_db
    def test_get_all_upcoming_episodes(self, faker) -> None:
        show = MediaItemShowFactory.create(year_end=timezone.now().date().year)
        MediaItemEpisodeFactory.create(imdb_id="tt1", show=show, release_date=None)
        MediaItemEpisodeFactory.create(imdb_id="tt2", show=show, release_date=timezone.now().date())
        MediaItemEpisodeFactory.create(
            imdb_id="tt3", show=show, release_date=timezone.now().date() + timedelta(days=1), season=6, episode=29
        )
        MediaItemEpisodeFactory.create(
            imdb_id="tt4", show=show, release_date=timezone.now().date() + timedelta(days=3), season=7, episode=2
        )
        MediaItemEpisodeFactory.create(
            imdb_id="tt5", show=show, release_date=timezone.now().date() + timedelta(days=3), season=6, episode=30
        )

        episodes = show.get_all_upcoming_episodes()
        assert len(episodes) == 4
        assert episodes[0].imdb_id == "tt3"
        assert episodes[1].imdb_id == "tt5"
        assert episodes[2].imdb_id == "tt4"
        assert episodes[3].imdb_id == "tt1"

    @pytest.mark.django_db
    def test_get_all_released_episodes(self) -> None:
        show = MediaItemShowFactory.create(year_end=timezone.now().date().year)
        MediaItemEpisodeFactory.create(imdb_id="tt1", show=show, release_date=None)
        MediaItemEpisodeFactory.create(
            imdb_id="tt2", show=show, release_date=timezone.now().date() - timedelta(days=1), season=6, episode=29
        )
        MediaItemEpisodeFactory.create(
            imdb_id="tt3", show=show, release_date=timezone.now().date() - timedelta(hours=1), season=7, episode=2
        )
        MediaItemEpisodeFactory.create(
            imdb_id="tt4", show=show, release_date=timezone.now().date() - timedelta(hours=1), season=6, episode=30
        )
        MediaItemEpisodeFactory.create(imdb_id="tt5", show=show, release_date=timezone.now().date())

        episodes = show.get_all_released_episodes()
        assert len(episodes) == 4
        assert episodes[0].imdb_id == "tt3"
        assert episodes[1].imdb_id == "tt4"
        assert episodes[2].imdb_id == "tt5"
        assert episodes[3].imdb_id == "tt2"
