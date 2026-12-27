from typing import cast

import pytest

from movie_tracker.media.metadata.models import (
    EpisodeMetadata,
    ItemMetadata,
    MovieMetadata,
    OmdbMediaType,
    ResultTypes,
    ShowMetadata,
)
from movie_tracker.media.metadata.provider import OmdbProvider


class TestOmdbProvider:
    @staticmethod
    def _find_by_imdb_id(imdb_id: str, results: list[ItemMetadata]) -> ItemMetadata:
        item = next(x for x in results if x.imdb_id == imdb_id)
        if item is None:
            raise ValueError(f"Item with {imdb_id} not found in results")
        return item

    @pytest.mark.parametrize("media_type", [None, OmdbMediaType.MOVIE])
    def test_search_movie(
        self, media_type, requests_mock, movie_the_departed, sample_movie_search_response_json
    ) -> None:
        requests_mock.get("https://www.omdbapi.com/", text=sample_movie_search_response_json)

        omdb = OmdbProvider()
        results = omdb.search(movie_the_departed.title, media_type=media_type)
        result = self._find_by_imdb_id(movie_the_departed.imdb_id, results.results)

        assert result.title == movie_the_departed.title
        assert result.year_start == movie_the_departed.year_start
        assert result.imdb_id == movie_the_departed.imdb_id
        assert result.poster is not None
        assert result.result_type == movie_the_departed.result_type
        assert results.total == 1
        assert results.page == 1

    @pytest.mark.parametrize("media_type", [None, OmdbMediaType.SHOW])
    def test_search_tv(self, media_type, requests_mock, tv_show_silicon_valley, sample_tv_search_response_json) -> None:
        requests_mock.get("https://www.omdbapi.com/", status_code=200, text=sample_tv_search_response_json)

        omdb = OmdbProvider()
        results = omdb.search(tv_show_silicon_valley.title, media_type=media_type)
        result = self._find_by_imdb_id(tv_show_silicon_valley.imdb_id, results.results)

        assert result.title == tv_show_silicon_valley.title
        assert result.year_start == tv_show_silicon_valley.year_start
        assert result.year_end == tv_show_silicon_valley.year_end
        assert result.imdb_id == tv_show_silicon_valley.imdb_id
        assert result.poster is not None
        assert result.result_type == tv_show_silicon_valley.result_type
        assert results.total == 1
        assert results.page == 1

    def test_get_movie(self, requests_mock, movie_the_departed, sample_movie_get_response_json) -> None:
        requests_mock.get("https://www.omdbapi.com/", text=sample_movie_get_response_json)

        result = OmdbProvider().get(movie_the_departed.imdb_id)

        result = cast(MovieMetadata, result)
        assert result.title == movie_the_departed.title
        assert result.year_start == movie_the_departed.year_start
        assert result.imdb_id == movie_the_departed.imdb_id
        assert result.dvd == movie_the_departed.dvd
        assert result.poster is not None
        assert result.result_type == movie_the_departed.result_type

    def test_get_tv(self, requests_mock, tv_show_silicon_valley, sample_tv_get_response_json) -> None:
        requests_mock.get("https://www.omdbapi.com/", text=sample_tv_get_response_json)

        result = OmdbProvider().get(tv_show_silicon_valley.imdb_id)

        result = cast(ShowMetadata, result)
        assert result.title == tv_show_silicon_valley.title
        assert result.year_start == tv_show_silicon_valley.year_start
        assert result.year_end == tv_show_silicon_valley.year_end
        assert result.imdb_id == tv_show_silicon_valley.imdb_id
        assert result.total_seasons == tv_show_silicon_valley.total_seasons
        assert result.result_type == ResultTypes.SHOW
        assert result.poster is not None
        assert result.result_type == tv_show_silicon_valley.result_type

    def test_get_tv_episode(self, requests_mock, tv_episode_silicon_valley, sample_episode_get_response_json) -> None:
        requests_mock.get("https://www.omdbapi.com/", text=sample_episode_get_response_json)

        result = OmdbProvider().get(tv_episode_silicon_valley.imdb_id)

        result = cast(EpisodeMetadata, result)
        assert result.title == tv_episode_silicon_valley.title
        assert result.year_start == tv_episode_silicon_valley.year_start
        assert result.year_end is None
        assert result.imdb_id == tv_episode_silicon_valley.imdb_id
        assert result.season == tv_episode_silicon_valley.season
        assert result.episode == tv_episode_silicon_valley.episode
        assert result.poster is not None
        assert result.result_type == tv_episode_silicon_valley.result_type

    def test_get_episodes(self, requests_mock, tv_episode_silicon_valley, sample_episodes_get_response_json) -> None:
        requests_mock.get("https://www.omdbapi.com/", text=sample_episodes_get_response_json)

        results = OmdbProvider().get_episodes(tv_episode_silicon_valley.imdb_id, 6)

        assert len(results) == 7
        for episode in results:
            episode = cast(EpisodeMetadata, episode)
            assert episode.series_imdb_id == tv_episode_silicon_valley.imdb_id
