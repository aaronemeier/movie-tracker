import datetime
import logging
import uuid
from urllib.parse import urljoin

from django.conf import settings
from django.core import exceptions as django_exceptions
from django.db import models
from django.db.models import Q
from django.db.models.query import QuerySet
from django.utils import timezone

from movie_tracker.core.models import TimestampedModel
from movie_tracker.core.utils import empty_string_if_none

from .choices import MediaType
from .contants import Locations
from .managers import SubscribedUnreleasedMediaItemManager
from .metadata.models import EpisodeMetadata, ItemMetadata, MovieMetadata, ShowMetadata

logger = logging.getLogger(__name__)


class MediaItem(TimestampedModel):
    GRACE_PERIOD_UNTIL_FULLY_RELEASED_IN_DAYS = 7

    hidden = models.BooleanField(default=False, help_text="Hide media item on home page")

    # Search results infos
    imdb_id = models.CharField(primary_key=True, max_length=1_000)
    media_type = models.IntegerField(default=MediaType.MOVIE, choices=MediaType.choices)
    title = models.CharField(max_length=1_000, blank=False)
    year_start = models.IntegerField(null=False)
    year_end = models.IntegerField(null=True, default=None)
    image_url = models.CharField(blank=True, default="", max_length=1_000)

    # Additional infos
    all_data_gathered = models.BooleanField(default=False)
    release_date = models.DateField(null=True, default=None)
    genre = models.CharField(blank=True, default="", max_length=1_000)
    director = models.CharField(blank=True, default="", max_length=1_000)
    writer = models.CharField(blank=True, default="", max_length=1_000)
    actors = models.CharField(blank=True, default="", max_length=1_000)
    plot = models.TextField(blank=True, default="")

    # Movie infos
    dvd_release_date = models.DateField(null=True, default=None)

    # Show infos
    total_seasons = models.IntegerField(null=True, default=None)

    # Episode infos
    show = models.ForeignKey("self", on_delete=models.CASCADE, related_name="episodes", null=True, default=None)
    season = models.IntegerField(null=True, default=None, blank=True)
    episode = models.IntegerField(null=True, default=None, blank=True)

    objects = models.Manager()
    subscribed_and_unreleased_objects = SubscribedUnreleasedMediaItemManager()

    class Meta:
        db_table = "media_item"
        verbose_name = "Media Item"
        verbose_name_plural = "Media Items"
        ordering = ["-release_date"]

    def __str__(self) -> str:
        return f"{self.title_formatted} - {self.imdb_id}"

    @property
    def imdb_url(self) -> str:
        return urljoin("https://www.imdb.com/title/", self.imdb_id)

    @property
    def title_formatted(self) -> str:
        if self.media_type == MediaType.EPISODE:
            show_title = self.show.title_formatted if self.show is not None else None
            return f"{show_title} - {self.episode_number_formatted}"
        return f"{self.title} ({self.year_start})"

    @property
    def episode_number_formatted(self) -> str:
        if self.is_episode:
            return f"S{self.season:02.0f}E{self.episode:02.0f}"
        return ""

    @property
    def show_title(self) -> str:
        if self.is_episode and self.show is not None:
            return self.show.title_formatted
        return ""

    @property
    def detail_url(self):
        return Locations.MEDIA_ITEM_URL.format(imdb_id=self.imdb_id)

    @property
    def is_episode(self) -> bool:
        return self.media_type == MediaType.EPISODE

    @property
    def latest_episode(self) -> MediaItem | None:
        if self.media_type != MediaType.SHOW:
            return None
        return MediaItem.objects.filter(show=self.show, season=self.total_seasons).order_by("-episode").first()

    @property
    def required_fields(self) -> list[str]:
        match self.media_type:
            case MediaType.SHOW:
                return ["total_seasons"]
            case MediaType.EPISODE:
                return ["show", "season", "episode"]
        return []

    def clean_fields(self, exclude=None):
        for field in self.required_fields:
            if getattr(self, field) is None:
                raise django_exceptions.ValidationError({field: f"Must be set for {MediaType.EPISODE}"})
        super().clean_fields(exclude)

    @classmethod
    def update_or_create_from_metadata(
        cls, item: MovieMetadata | ShowMetadata | EpisodeMetadata, full_data_collected=False
    ) -> tuple[MediaItem, bool]:
        return cls.objects.update_or_create(
            imdb_id=item.imdb_id, defaults=MediaItem._prepare_metadata(item, full_data_collected)
        )

    @classmethod
    def bulk_create_from_metadata_list(cls, results: list[ItemMetadata]) -> list[MediaItem]:
        items = [MediaItem(**MediaItem._prepare_metadata(result)) for result in results]
        return MediaItem.objects.bulk_create(items, ignore_conflicts=True)

    @staticmethod
    def _prepare_metadata(item: ItemMetadata, full_data_collected=False) -> dict:
        # Search results infos
        media_item_data = {
            "imdb_id": item.imdb_id,
            "media_type": MediaType.get_media_type_by_result_type(item.result_type),
            "title": item.title,
            "year_start": item.year_start,
            "year_end": item.year_end,
            "image_url": empty_string_if_none(item.poster),
        }

        # Additional infos
        if full_data_collected:
            media_item_data |= {
                "all_data_gathered": True,
                "release_date": item.released,
                "genre": empty_string_if_none(item.genre),
                "director": empty_string_if_none(item.director),
                "writer": empty_string_if_none(item.writer),
                "actors": empty_string_if_none(item.actors),
                "plot": empty_string_if_none(item.plot),
            }

        if isinstance(item, MovieMetadata):
            if item.dvd is not None and item.dvd <= datetime.date.today():
                media_item_data["dvd_release_date"] = item.dvd

        elif isinstance(item, ShowMetadata):
            media_item_data["total_seasons"] = item.total_seasons

        elif isinstance(item, EpisodeMetadata):
            series_imdb_id = item.series_imdb_id
            show = MediaItem.objects.filter(imdb_id=series_imdb_id).first()
            media_item_data |= {
                "show": show,
                "season": item.season,
                "episode": item.episode,
            }

        return media_item_data

    def is_show_fully_released(self) -> bool:
        if self.media_type != MediaType.SHOW:
            raise ValueError("Can only be calculated on Shows")

        if (year_end := self.year_end) is not None:
            if (current_year := timezone.now().year) > year_end:
                return True

            if current_year == year_end:
                latest_episode = (
                    MediaItem.objects.filter(show=self, season=self.total_seasons).order_by("-episode").first()
                )
                if latest_episode is not None:
                    return self._is_date_greater_outside_grace_period(latest_episode.release_date)

        return False

    @staticmethod
    def _is_date_greater_outside_grace_period(release_date: datetime.date | None) -> bool:
        if release_date is not None:
            return release_date <= timezone.now().date() - datetime.timedelta(
                days=MediaItem.GRACE_PERIOD_UNTIL_FULLY_RELEASED_IN_DAYS
            )
        return False

    def get_all_upcoming_episodes(self) -> QuerySet[MediaItem]:
        if self.media_type != MediaType.SHOW or self.is_show_fully_released():
            return MediaItem.objects.none()

        return MediaItem.objects.filter(
            Q(media_type=MediaType.EPISODE)
            & Q(show=self)
            & Q(Q(release_date__isnull=True) | Q(release_date__gt=timezone.now().date()))
        ).order_by("release_date", "season", "episode")

    def get_all_released_episodes(self, since: datetime.date | None = None) -> QuerySet[MediaItem]:
        if self.media_type != MediaType.SHOW or self.is_show_fully_released():
            return MediaItem.objects.none()

        kwargs = {}
        if since is not None:
            kwargs["release_date__gt"] = since

        return MediaItem.objects.filter(
            media_type=MediaType.EPISODE, show=self, release_date__lte=timezone.now().date(), **kwargs
        ).order_by("-release_date", "-season", "-episode")


class Subscription(TimestampedModel):
    uuid = models.UUIDField(default=uuid.uuid4, primary_key=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="subscriptions",
        null=False,
    )
    media = models.ForeignKey(MediaItem, on_delete=models.CASCADE, related_name="subscriptions", null=False)
    last_notification_sent_for = models.ForeignKey(
        MediaItem, on_delete=models.CASCADE, related_name="notifications", null=True
    )
    last_notification_sent_at = models.DateTimeField(default=None, null=True)
    final_notification_sent = models.BooleanField(default=False)
    imported_from_plex = models.BooleanField(default=False)

    class Meta:
        db_table = "subscription"
        verbose_name = "Subscription"
        verbose_name_plural = "Subscriptions"
        unique_together = ["user", "media"]

    def __str__(self) -> str:
        return f"{self.user} - {self.media}"
