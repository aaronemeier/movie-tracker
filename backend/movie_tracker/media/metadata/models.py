from abc import ABC
from dataclasses import asdict, dataclass
from datetime import date
from enum import Enum, IntEnum
from operator import attrgetter

from .utils import parse_date, parse_int, parse_string, parse_years


class OmdbMediaType(Enum):
    SHOW = "series"
    MOVIE = "movie"
    EPISODE = "episode"


class ResultTypes(IntEnum):
    MOVIE = 0
    SHOW = 1
    EPISODE = 2
    UNKNOWN = 3

    @staticmethod
    def from_media_type(media_type: str | None) -> ResultTypes:
        if media_type == OmdbMediaType.SHOW.value:
            return ResultTypes.SHOW

        if media_type == OmdbMediaType.MOVIE.value:
            return ResultTypes.MOVIE

        if media_type == OmdbMediaType.EPISODE.value:
            return ResultTypes.EPISODE

        return ResultTypes.UNKNOWN


@dataclass(init=True, repr=True, order=True)
class ItemMetadata(ABC):
    title: str
    imdb_id: str
    url: str
    result_type: int = ResultTypes.UNKNOWN

    year_start: int | None = None
    year_end: int | None = None
    poster: str | None = None

    released: date | None = None
    genre: str | None = None
    director: str | None = None
    writer: str | None = None
    actors: str | None = None
    plot: str | None = None
    imdb_rating: str | None = None

    @classmethod
    def from_result_dict(cls, result: dict) -> ItemMetadata | MovieMetadata | ShowMetadata | EpisodeMetadata:
        year_start, year_end = parse_years(result.get("year"))

        item = ItemMetadata(
            result_type=cls.result_type,
            title=result["title"],
            imdb_id=result["imdb_id"],
            url=f"https://www.imdb.com/title/{result['imdb_id']}",
            year_start=year_start,
            year_end=year_end,
            poster=parse_string(result.get("poster")),
            # Additional data
            released=parse_date(result.get("released")),
            genre=parse_string(result.get("genre")),
            director=parse_string(result.get("director")),
            writer=parse_string(result.get("writer")),
            actors=parse_string(result.get("actors")),
            plot=parse_string(result.get("plot")),
            imdb_rating=parse_string(result.get("imdb_rating")),
        )

        if item.result_type == ResultTypes.UNKNOWN and result.get("type") is not None:
            item.result_type = ResultTypes.from_media_type(result["type"])

        if item.result_type == ResultTypes.MOVIE:
            return MovieMetadata(**asdict(item), dvd=parse_date(result.get("dvd")))

        if item.result_type == ResultTypes.SHOW:
            return ShowMetadata(**asdict(item), total_seasons=parse_int(result.get("total_seasons", 0)))

        if item.result_type == ResultTypes.EPISODE:
            return EpisodeMetadata(
                **asdict(item),
                season=parse_int(result.get("season")),
                episode=parse_int(result.get("episode")),
                series_imdb_id=result.get("series_imdb_id"),
            )

        return item


@dataclass(init=True, repr=True, order=True)
class MovieMetadata(ItemMetadata):
    result_type: int = ResultTypes.MOVIE
    dvd: date | None = None


@dataclass(init=True, repr=True, order=True)
class ShowMetadata(ItemMetadata):
    result_type: int = ResultTypes.SHOW
    total_seasons: int | None = None


@dataclass(init=True, repr=True, order=True)
class EpisodeMetadata(ItemMetadata):
    result_type: int = ResultTypes.EPISODE
    series_imdb_id: str | None = None
    season: int | None = None
    episode: float | None = None  # Multipart episodes are floating point (i.e. 1.1)


@dataclass(init=False, repr=True, order=True)
class SearchResultMetadata:
    results: list[ItemMetadata]
    page: int = 0
    total: int = 0

    def __init__(self, results=None, page=0, total=0) -> None:
        self.results = results if results is not None else []
        self.page = page
        self.total = total

    @property
    def results_sorted_by_year(self):
        return sorted(self.results, key=attrgetter("year_start"), reverse=True)
