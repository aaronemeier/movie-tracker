from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from movie_tracker.media.feeds import MediaSubscriptionFeed

api_urls = [
    path("auth/", include("movie_tracker.authentication.urls")),
    path("users/", include("movie_tracker.users.urls")),
    path("media/", include("movie_tracker.media.urls")),
    path("calendar/<uuid:uuid>/calendar.ics", view=MediaSubscriptionFeed(), name="calendar"),
]

urlpatterns = [
    *static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT),
    path(settings.ADMIN_URL, admin.site.urls),
    path("", include((api_urls, "movie_tracker"), namespace="v1")),
    path("schema", SpectacularAPIView.as_view(api_version="v1"), name="schema"),
    path("swagger", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger"),
]

if settings.DEBUG and "debug_toolbar" in settings.INSTALLED_APPS:
    import debug_toolbar

    urlpatterns += [path("__debug__/", include(debug_toolbar.urls))]
