from django.urls import path, register_converter

from . import views
from .converters import ImdbIdPathConverter

register_converter(ImdbIdPathConverter, "imdb_id")

app_name = "media"

anonymous_urls = [
    path("", view=views.MediaListView.as_view(), name="list"),
    path("<imdb_id:pk>/", views.MediaDetailView.as_view(), name="detail"),
    path("search/", view=views.SearchView.as_view(), name="search"),
]

authenticated_urls = [
    path("subscriptions/", view=views.SubscriptionListCreateView.as_view(), name="subscription-list-create"),
    path("subscriptions/<uuid:uuid>/", view=views.SubscriptionDetailView.as_view(), name="subscription-detail"),
    path("submit-check-metadata-job/<imdb_id:imdb_id>/", view=views.submit_check_metadata_job, name="check-metadata"),
]

urlpatterns = anonymous_urls + authenticated_urls
