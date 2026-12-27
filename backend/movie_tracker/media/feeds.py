import logging
from typing import Any

from django.conf import settings
from django.core.handlers.wsgi import WSGIRequest
from django.db.models import Q
from django.utils.timezone import get_current_timezone
from django_ical.views import ICalFeed

from movie_tracker.media.models import MediaItem, Subscription
from movie_tracker.users.models import User

from .choices import MediaType
from .contants import Locations

logger = logging.getLogger(__name__)


class MediaSubscriptionFeed(ICalFeed):
    product_id = f"-//{settings.APP_FRONTEND_DOMAIN}//{settings.APP_NAME}//EN"

    timezone = get_current_timezone()
    file_name = "calendar.ics"

    title = "Media Subscriptions"
    link = Locations.SUBSCRIPTIONS_URL
    feed_url = ""

    def get_object(self, request: WSGIRequest, *args: Any, **kwargs: dict[str, Any]) -> User | None:
        return User.objects.filter(calendar_uuid=str(kwargs.get("uuid")), calendar_enabled=True).first()

    _items = None

    def __call__(self, request, *args, **kwargs):
        self._items = None
        return super().__call__(request, *args, **kwargs)

    def items(self, user):
        subscriptions_per_user = Subscription.objects.filter(user=user).values_list("media__imdb_id", flat=True)
        if self._items is None:
            self._items = (
                MediaItem.objects.filter(
                    imdb_id__in=MediaItem.objects.filter(
                        Q(Q(media_type=MediaType.MOVIE) & Q(imdb_id__in=subscriptions_per_user))
                        | Q(Q(media_type=MediaType.EPISODE) & Q(show__imdb_id__in=subscriptions_per_user))
                    )
                )
                .order_by("-release_date")
                .select_related("show")
            )
        return self._items

    def item_title(self, item: MediaItem):
        return item.title_formatted

    def item_description(self, item: MediaItem):
        return item.plot

    @staticmethod
    def item_start_datetime(item: MediaItem):
        return item.release_date

    def item_link(self, item: MediaItem):
        return Locations.MEDIA_ITEM_URL.format(imdb_id=item.imdb_id)
