from __future__ import annotations

import logging
import math
import re
from typing import Any
from uuid import UUID

from django.contrib.auth.models import AnonymousUser
from django.db import IntegrityError, transaction
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework.utils.serializer_helpers import ReturnDict

from movie_tracker_config.contants import CeleryQueues

from . import tasks
from .choices import MediaSearchType, MediaType
from .exceptions import SubscriptionAlreadyExists, SubscriptionNotAllowedForMediaType
from .metadata.models import SearchResultMetadata
from .metadata.provider import OmdbMediaType, OmdbProvider
from .models import MediaItem, Subscription

logger = logging.getLogger(__name__)


class SearchRequestSerializer(serializers.Serializer):
    query = serializers.RegexField(regex=r"^[\w\s]+\Z", required=True, allow_blank=True, max_length=100)
    media_type = serializers.ChoiceField(choices=MediaSearchType.choices, default=MediaSearchType.ALL, required=False)
    page = serializers.IntegerField(min_value=1, default=1, required=False)
    _provider = OmdbProvider()

    def validate(self, attrs: Any) -> Any:
        if attrs["media_type"] == MediaSearchType.IMDB:
            query = str(attrs["query"])
            regex = re.compile(r"^tt[0-9]+\Z")
            if not regex.search(query):
                raise serializers.ValidationError({"query": "Please enter a valid IMDB id."}, "invalid_imdb_id")

        return super().validate(attrs)

    def search(self):
        results = self._get_search_results(
            query=self.validated_data["query"],
            media_type=self.validated_data["media_type"],
            page=self.validated_data["page"],
        )
        MediaItem.bulk_create_from_metadata_list(results.results)

        count = float(results.total)
        page_size = 10
        total_pages = math.ceil(count / page_size)
        page = results.page
        return SearchResponseSerializer(
            {
                "count": count,
                "next": page + 1 if page < total_pages else None,
                "previous": page - 1 if page > 1 else None,
                "page": results.page,
                "total_pages": total_pages,
                "results": [
                    SearchItemSerializer(
                        {
                            "imdb_id": result.imdb_id,
                            "title": result.title,
                            "year_start": result.year_start,
                            "year_end": result.year_end,
                            "image_url": result.poster,
                            "media_type": result.result_type,
                        }
                    ).data
                    for result in results.results_sorted_by_year
                ],
            }
        )

    def _get_search_results(self, query, media_type, page=1) -> SearchResultMetadata:
        if int(media_type) == MediaSearchType.MOVIE:
            return self._provider.search(query, page=page, media_type=OmdbMediaType.MOVIE)

        if int(media_type) == MediaSearchType.SHOW:
            return self._provider.search(query, page=page, media_type=OmdbMediaType.SHOW)

        if int(media_type) == MediaSearchType.IMDB:
            return self._provider.search_imdb(query)

        return self._provider.search(query, page=page)


class SearchItemSerializer(serializers.Serializer):
    imdb_id = serializers.CharField()
    title = serializers.CharField()
    year_start = serializers.CharField()
    year_end = serializers.CharField()
    image_url = serializers.URLField()
    media_type = serializers.ChoiceField(choices=MediaType.choices, default=MediaType.MOVIE, required=False)


class SearchResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.IntegerField()
    previous = serializers.IntegerField()
    page = serializers.IntegerField()
    total_pages = serializers.IntegerField()
    results = SearchItemSerializer(many=True)

    class Meta:
        read_only_fields = (
            "count",
            "next",
            "previous",
            "page",
            "total_pages",
            "results",
        )
        fields = read_only_fields


class MediaItemSerializer(serializers.ModelSerializer):
    subscription = serializers.SerializerMethodField()
    is_released = serializers.SerializerMethodField()
    upcoming_episode = serializers.SerializerMethodField()

    class Meta:
        model = MediaItem
        ordering = ["-release_date"]
        read_only_fields = (
            # Basic
            "imdb_id",
            "updated_at",
            "media_type",
            "title",
            "title_formatted",
            "show_title",
            "year_start",
            "year_end",
            "image_url",
            "imdb_url",
            # Additional
            "all_data_gathered",
            "release_date",
            "genre",
            "director",
            "writer",
            "actors",
            "plot",
            # Movie
            "dvd_release_date",
            # Show
            "total_seasons",
            # Episode
            "show",
            "season",
            "episode",
            "episode_number_formatted",
            # Calculated
            "subscription",
            "is_released",
            "upcoming_episode",
        )
        fields = read_only_fields

    def get_subscription(self, obj: MediaItem) -> None | UUID:
        try:
            request = self.context.get("request")
            if request is None:
                return None
            user = request.user
            if isinstance(user, AnonymousUser):
                return None
            return Subscription.objects.get(user=user, media=obj).uuid
        except AttributeError, Subscription.DoesNotExist:
            return None

    @staticmethod
    def get_is_released(obj: MediaItem) -> bool:
        return False if obj.release_date is None else obj.release_date < timezone.now().date()

    @extend_schema_field(OpenApiTypes.OBJECT)
    def get_upcoming_episode(self, obj: MediaItem) -> ReturnDict | None:
        if obj.media_type != MediaType.SHOW:
            return None
        upcoming_episode = obj.get_all_upcoming_episodes().first()
        return None if upcoming_episode is None else MediaItemSerializer(upcoming_episode).data


class SubscriptionSerializer(serializers.ModelSerializer):
    media_info = MediaItemSerializer(read_only=True, source="media")

    class Meta:
        model = Subscription
        read_only_fields = ("uuid", "media_info")
        write_only_fields = ("media",)
        fields = read_only_fields + write_only_fields
        ordering = ["-media__release_date"]

    def validate(self, attrs: Any) -> Any:
        validated_data = super().validate(attrs)

        media = validated_data.get("media")
        if media.media_type not in (MediaType.SHOW, MediaType.MOVIE):
            raise SubscriptionNotAllowedForMediaType

        return validated_data

    def create(self, validated_data):
        request_user = self.context.get("user")
        validated_data = validated_data | {"user": request_user}

        try:
            instance = super().create(validated_data)
            transaction.on_commit(
                lambda: tasks.get_new_metadata.s(instance.media.imdb_id).apply_async(queue=CeleryQueues.HIGH_PRIORITY)
            )
            return instance

        except IntegrityError as e:
            raise SubscriptionAlreadyExists from e
