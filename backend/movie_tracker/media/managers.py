from django.db import models
from django.db.models import Q, QuerySet
from django.utils import timezone

from movie_tracker.media.choices import MediaType


class SubscribedUnreleasedMediaItemManager(models.Manager):
    def get_queryset(self) -> QuerySet:
        """Get queryset for subscribed and unreleased media items"""
        return (
            super()
            .get_queryset()
            .filter(
                Q(subscriptions__isnull=False)
                & Q(image_url__isnull=False)
                & (
                    Q(media_type=MediaType.MOVIE) & (Q(release_date__isnull=False) & Q(release_date__gt=timezone.now()))
                    | Q(media_type=MediaType.SHOW) & (Q(year_end__isnull=True) | Q(year_end__gt=timezone.now().year))
                )
            )
            .exclude(image_url="")
            .order_by("release_date")
        ).distinct()
