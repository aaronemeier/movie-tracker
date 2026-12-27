import logging

import requests
from django.conf import settings
from requests import HTTPError, ReadTimeout, Session
from requests.adapters import ConnectTimeout, ProxyError

from .exceptions import (
    MetadataNotFoundException,
    MetadataParseException,
    MetadataTimeoutException,
    MetadataUnknownException,
)
from .models import (
    EpisodeMetadata,
    ItemMetadata,
    MovieMetadata,
    OmdbMediaType,
    ResultTypes,
    SearchResultMetadata,
    ShowMetadata,
)
from .utils import convert_camelcase_to_underscore

logger = logging.getLogger(__name__)


class OmdbProvider:
    _TIMEOUT = 10
    _session = None

    _api_key = settings.OMDB_API_KEY
    _url = "https://www.omdbapi.com"

    @property
    def session(self) -> Session:
        if self._session is None:
            self._session = requests.session()
            self._session.headers.update(
                {
                    "accept-language": "en-US",
                }
            )
        return self._session

    def _get_response(self, url, **kwargs) -> dict:
        try:
            response = self.session.get(url, timeout=self._TIMEOUT, **kwargs).json()

            if response["Response"] != "True":
                logger.warning("Error in response: %s", response)
                if (error_message := response.get("Error")) is not None:
                    if error_message == "Incorrect IMDb ID.":
                        raise MetadataNotFoundException
                raise MetadataUnknownException(response)

            return response

        except (ReadTimeout, ProxyError, ConnectTimeout) as e:
            raise MetadataTimeoutException from e

        except HTTPError as e:
            raise MetadataUnknownException from e

    def search(self, query: str, page=1, page_size=10, media_type: OmdbMediaType | None = None) -> SearchResultMetadata:
        """Search series or movie"""

        search_results = SearchResultMetadata(page=page)
        if media_type is None:
            movie_results = self.search(query, page, page_size, OmdbMediaType.MOVIE)
            series_results = self.search(query, page, page_size, OmdbMediaType.SHOW)
            search_results.results = movie_results.results + series_results.results
            # Might lose a few results per page, but the last page actually returns results
            search_results.total = max(movie_results.total, series_results.total)

        else:
            try:
                response = self._get_response(
                    self._url,
                    params={
                        "apikey": self._api_key,
                        "s": query,
                        "page": page,
                        "type": media_type.value,
                    },
                )

            except MetadataUnknownException:
                return search_results

            if total_results := int(response["totalResults"]):
                search_results.total = total_results

            for result in self._format_search_list(response.get("Search", [])):
                item = ItemMetadata.from_result_dict(result)

                if item.result_type != ResultTypes.UNKNOWN:
                    search_results.results.append(item)
        return search_results

    def search_imdb(self, imdb_id: str) -> SearchResultMetadata:
        result = self.get(imdb_id)
        search_results = SearchResultMetadata(results=[], page=1, total=0)
        if result is not None:
            search_results.total = 1
            search_results.results.append(result)
        return search_results

    def _format_search_list(self, items):
        """Format each search item using `format_search_item`"""
        return [self._format_search_item(item) for item in items]

    def _format_search_item(self, item):
        """Format search item by converting dict key case from camel case to snake cases"""
        if not isinstance(item, dict):
            return item

        if "Error" in item:
            return {}

        return {
            convert_camelcase_to_underscore(key): (
                self._format_search_list(value) if isinstance(value, list) else value
            )
            for key, value in item.items()
        }

    def get(self, imdb_id: str) -> ItemMetadata | MovieMetadata | ShowMetadata | EpisodeMetadata:
        """Get Metadata for an IMDB id"""
        response = self._get_response(
            self._url,
            params={
                "apikey": self._api_key,
                "i": imdb_id,
                "plot": "full",
                "tomatoes": "true",
            },
        )

        try:
            result = self._format_search_item(response)
            item = ItemMetadata.from_result_dict(result)
            if item.result_type != ResultTypes.UNKNOWN:
                return item

        except KeyError as e:
            raise MetadataParseException from e

        raise MetadataNotFoundException()

    def get_episodes(self, imdb_id: str, season: int) -> list[ItemMetadata | EpisodeMetadata]:
        """Get episode metadata based on IMDB id of a series"""
        try:
            response = self._get_response(self._url, params={"apikey": self._api_key, "i": imdb_id, "season": season})
        except MetadataUnknownException:
            return []

        episodes = []
        for result in self._format_search_list(response.get("Episodes", [])):
            result["series_imdb_id"] = imdb_id
            episodes.append(EpisodeMetadata.from_result_dict(result))

        return episodes

    def get_all_episodes(self, imdb_id: str, series=None, start_season=1) -> list[ItemMetadata | EpisodeMetadata]:
        """Get all episode metadata from a series by imdb_id"""
        series = self.get(imdb_id) if series is None else series
        episodes: list[ItemMetadata | EpisodeMetadata] = []
        if series is None or series.result_type != ResultTypes.SHOW:
            return episodes

        if series.total_seasons is not None:
            for season in range(start_season, series.total_seasons + 1):
                episodes += self.get_episodes(imdb_id, season)
            return episodes

        # We're assuming that no total_seasons comes from missing/incomplete data
        # and try to resolve as many episodes as possible
        season = 1
        while True:
            try:
                episodes += self.get_episodes(imdb_id, season)
                season += 1

            except MetadataNotFoundException:
                break

        return episodes
