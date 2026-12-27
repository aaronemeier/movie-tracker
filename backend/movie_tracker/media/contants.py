from urllib.parse import urljoin

from django.conf import settings


class Locations:
    MEDIA_ITEM_URL = urljoin(settings.APP_FRONTEND_URL, "/title/{imdb_id}/")
    SUBSCRIPTIONS_URL = urljoin(settings.APP_FRONTEND_URL, "/watchlist/")
