import pytest

from movie_tracker.media.models import MediaItem
from tests.factories import MediaItemEpisodeUnreleasedFactory, SubscriptionFactory


class TestSubscribedUnreleasedMediaItemManager:
    @pytest.mark.django_db
    def test_get_queryset(self) -> None:
        episode = MediaItemEpisodeUnreleasedFactory(image_url="https://example.com/image.jpg")
        SubscriptionFactory.create_batch(size=3, media=episode.show)

        results = MediaItem.subscribed_and_unreleased_objects.all()

        assert results.count() == 1
