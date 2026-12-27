from collections import defaultdict
from datetime import timedelta
from urllib.parse import urljoin

from celery import group
from celery.schedules import crontab
from celery.utils.log import get_task_logger
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import F, Model, Q
from django.utils import timezone
from django_celery_beat.models import PeriodicTask

from movie_tracker.core.base.task_utils import redis_lock
from movie_tracker.users.models import User as UserModel
from movie_tracker_config import celery_app
from movie_tracker_config.contants import CeleryQueues

from .choices import MediaType
from .emails import ReleaseEmail
from .id_mapping import map_tvdb_ids_to_imdb_ids
from .metadata.exceptions import MetadataNotFoundException, MetadataTimeoutException, MetadataUnknownException
from .metadata.models import ResultTypes
from .metadata.provider import OmdbProvider
from .models import MediaItem, Subscription
from .plex_rss import get_watch_list_items

logger = get_task_logger(__name__)


User: type[UserModel | Model] = get_user_model()


@celery_app.on_after_finalize.connect
def setup_periodic_tasks(sender, **kwargs):
    if not settings.CELERY_ENABLE_SCHEDULED_TASKS:
        logger.info("Disabling periodic tasks")
        deleted_rows, _ = PeriodicTask.objects.filter(
            name__in=("check_unreleased", "send_release_emails", "sync_all_plex_watchlists")
        ).delete()
        logger.info("Deleted %s periodic tasks", deleted_rows)
    else:
        logger.info("Enabling periodic tasks")
        sender.add_periodic_task(crontab(minute="*/15"), check_unreleased.s(), name="check_unreleased")
        sender.add_periodic_task(crontab(hour="5", minute="0"), send_release_emails.s(), name="send_release_emails")
        sender.add_periodic_task(
            crontab(hour="4", minute="0"), sync_all_plex_watchlists.s(), name="sync_all_plex_watchlists"
        )


@celery_app.task(bind=True, soft_time_limit=30 * 60, time_limit=30 * 60)
def check_unreleased(self):
    lock_id = f"{self.name}"
    with redis_lock(lock_id, self.app.oid) as acquired:
        if acquired:
            _check_unreleased()


def _check_unreleased():
    logger.info("Scheduling tasks for media items that have no release information or not all data gathered")
    subscribed_unreleased_or_not_gathered_media_items = MediaItem.objects.filter(
        Q(subscriptions__isnull=False) & Q(Q(release_date__isnull=True) | Q(release_date__gt=timezone.now()))
        | Q(all_data_gathered=False)
    ).select_related("show")

    metadata_jobs = []
    for media_item in subscribed_unreleased_or_not_gathered_media_items:
        show_imdb_id = None
        if media_item.media_type == MediaType.EPISODE and (show := media_item.show) is not None:
            show_imdb_id = show.imdb_id
        metadata_jobs.append(get_new_metadata.s(media_item.imdb_id, show_imdb_id))
    group(metadata_jobs).apply_async()


@celery_app.task(
    bind=True,
    autoretry_for=(MetadataTimeoutException,),
    max_retries=3,
    throws=(MetadataTimeoutException, MetadataNotFoundException, MetadataUnknownException),
    soft_time_limit=1 * 60,
    time_limit=1.1 * 60,
)
def get_new_metadata(self, imdb_id, show_imdb_id=None):
    logger.debug("Getting new metadata for imdb_id=%s", imdb_id)
    lock_id = f"{self.name}-{imdb_id}"
    with redis_lock(lock_id, self.app.oid) as acquired:
        if acquired:
            _get_new_metadata(imdb_id, show_imdb_id)


def _get_new_metadata(imdb_id, show_imdb_id=None):
    provider = OmdbProvider()
    metadata = provider.get(imdb_id)
    result_type = metadata.result_type

    if result_type == ResultTypes.EPISODE and show_imdb_id is not None:
        # Necessary, because sometimes the show is not correctly set on OMDB
        metadata.series_imdb_id = show_imdb_id

    media_item, created = MediaItem.update_or_create_from_metadata(metadata, full_data_collected=True)
    logger.debug("%s media_item=%s", "Created" if created else "Updated", media_item)

    if result_type == ResultTypes.SHOW:
        logger.debug("Found result_type=%s. Getting Metadata for episodes of imdb_id=%s", result_type, imdb_id)
        episodes = provider.get_all_episodes(imdb_id, series=metadata)
        logger.debug("Found number_of_episodes=%s", len(episodes))

        jobs = []
        for episode in episodes:
            logger.debug("Episode: %s", episode)
            job = get_new_metadata.s(episode.imdb_id, show_imdb_id=imdb_id)
            jobs.append(job)

        logger.debug("Starting new jobs count=%s", len(jobs))

        group(jobs).apply_async(queue=CeleryQueues.HIGH_PRIORITY)


@celery_app.task(bind=True, soft_time_limit=10 * 60, time_limit=10 * 60 + 30)
def sync_plex_watchlist(self, user_id):
    lock_id = f"{self.name}-{user_id}"
    with redis_lock(lock_id, self.app.oid) as acquired:
        if acquired:
            _sync_plex_watchlist(user_id)


def _sync_plex_watchlist(user_id):
    user = UserModel.objects.get(pk=user_id)
    if not user.plex_watchlist_rss_url:
        logger.info("User user_id=%s has no Plex watchlist RSS URL set, skipping sync", user_id)
        return

    try:
        items = get_watch_list_items(user.plex_watchlist_rss_url)
    except RuntimeError, ValueError:
        logger.exception("Failed to fetch or parse Plex watchlist RSS feed for user_id=%s, aborting sync", user_id)
        return

    imdb_ids, deletion_safe = _resolve_watch_list_imdb_ids(items, user_id)

    for imdb_id in imdb_ids:
        if not MediaItem.objects.filter(pk=imdb_id).exists():
            try:
                _get_new_metadata(imdb_id)
            except MetadataNotFoundException, MetadataTimeoutException, MetadataUnknownException:
                logger.exception("Failed to get metadata for imdb_id=%s, skipping subscription", imdb_id)
                continue
        _, created = Subscription.objects.get_or_create(
            user=user, media_id=imdb_id, defaults={"imported_from_plex": True}
        )
        if created:
            logger.info("Created Plex-imported subscription for user_id=%s and imdb_id=%s", user_id, imdb_id)

    if deletion_safe:
        deleted_rows, _ = (
            Subscription.objects.filter(user=user, imported_from_plex=True).exclude(media_id__in=imdb_ids).delete()
        )
        if deleted_rows:
            logger.info(
                "Deleted %s Plex-imported subscriptions no longer on the feed of user_id=%s", deleted_rows, user_id
            )
    else:
        logger.warning(
            "Skipping deletion of Plex-imported subscriptions for user_id=%s due to mapping failures", user_id
        )


def _resolve_watch_list_imdb_ids(items, user_id) -> tuple[set[str], bool]:
    imdb_ids: set[str] = set()
    tvdb_ids: set[str] = set()
    for item in items:
        guid = item.guid or ""
        if guid.startswith("imdb://"):
            imdb_ids.add(guid.removeprefix("imdb://"))

        elif guid.startswith("tvdb://"):
            tvdb_ids.add(guid.removeprefix("tvdb://"))

        else:
            logger.warning("Unknown guid scheme guid=%s in Plex watchlist of user_id=%s, skipping", guid, user_id)

    if not tvdb_ids:
        return imdb_ids, True

    tvdb_ids_to_imdb_ids = map_tvdb_ids_to_imdb_ids(tvdb_ids)
    all_resolved = True
    for tvdb_id, imdb_id in tvdb_ids_to_imdb_ids.items():
        if imdb_id is None:
            logger.warning("Could not map tvdb_id=%s to an IMDB id for user_id=%s", tvdb_id, user_id)
            all_resolved = False
        else:
            imdb_ids.add(imdb_id)
    return imdb_ids, all_resolved


@celery_app.task(bind=True, soft_time_limit=5 * 60, time_limit=5 * 60 + 30)
def sync_all_plex_watchlists(self):
    lock_id = f"{self.name}"
    with redis_lock(lock_id, self.app.oid) as acquired:
        if acquired:
            user_ids = (
                UserModel.objects.filter(is_active=True).exclude(plex_watchlist_rss_url="").values_list("pk", flat=True)
            )
            logger.info("Scheduling Plex watchlist sync for %s users", len(user_ids))
            group(sync_plex_watchlist.s(user_id) for user_id in user_ids).apply_async()


@celery_app.task(bind=True, soft_time_limit=30 * 60, time_limit=31 * 60)
def send_release_emails(self):
    lock_id = f"{self.name}"
    with redis_lock(lock_id, self.app.oid) as acquired:
        if acquired:
            _send_release_emails()


def _send_release_emails() -> None:
    media_items_per_user: dict[UserModel, list[tuple[Subscription, list[MediaItem]]]] = defaultdict(list)
    logger.info("Collecting movie subscriptions, that have not been processed yet")
    users_with_daily_notification_turned_on = UserModel.objects.filter(send_daily_notifications=True)
    users_with_weekly_notification_turned_on = UserModel.objects.filter(send_daily_notifications=False)
    released_movie_subscriptions = Subscription.objects.filter(
        Q(media__media_type=MediaType.MOVIE)
        # Only process released media items, that have been released since the subscription was created
        & Q(media__release_date__isnull=False)
        & Q(media__release_date__lte=timezone.now())
        & Q(media__release_date__gt=F("created_at"))
        # Final notification is True once the release notification for the movie has been sent
        & Q(final_notification_sent=False)
        & Q(
            # Collect weekly notifications
            Q(
                Q(user__in=users_with_weekly_notification_turned_on)
                & Q(
                    Q(last_notification_sent_at=None)
                    | Q(last_notification_sent_at__lt=timezone.now() - timedelta(days=7))
                )
            )
            # Collect daily notifications
            | Q(
                Q(user__in=users_with_daily_notification_turned_on)
                & Q(
                    Q(last_notification_sent_at=None)
                    | Q(last_notification_sent_at__lt=timezone.now() - timedelta(days=1))
                )
            )
        )
    ).select_related("media")
    for movie_subscription in released_movie_subscriptions:
        user = movie_subscription.user
        value = movie_subscription, [movie_subscription.media]
        media_items_per_user[user].append(value)

    logger.info("Found %s unprocessed movie subscriptions", len(released_movie_subscriptions))

    logger.info("Collecting show subscriptions, that have not been processed yet")
    released_show_subscriptions = Subscription.objects.filter(
        Q(media__media_type=MediaType.SHOW)
        # Only process released media items, that have been released since the subscription was created
        & Q(media__release_date__isnull=False)
        & Q(media__release_date__lte=timezone.now())
        & Q(media__release_date__gt=F("created_at"))
        # Final notification is True when the last episode of the show was released and notification has been sent
        & Q(final_notification_sent=False)
        & Q(
            # Collect weekly notifications
            Q(
                Q(user__in=users_with_weekly_notification_turned_on)
                & Q(
                    Q(last_notification_sent_at=None)
                    | Q(last_notification_sent_at__lt=timezone.now() - timedelta(days=7))
                )
            )
            # Collect daily notifications
            | Q(
                Q(user__in=users_with_daily_notification_turned_on)
                & Q(
                    Q(last_notification_sent_at=None)
                    | Q(last_notification_sent_at__lt=timezone.now() - timedelta(days=1))
                )
            )
        )
    ).select_related("media")
    logger.info("Found %s show subscriptions with active shows", len(released_show_subscriptions))
    for show_subscription in released_show_subscriptions:
        show = show_subscription.media
        released_episodes = show.get_all_released_episodes(since=show_subscription.created_at)

        last_episode_notified = show_subscription.last_notification_sent_for
        if last_episode_notified is not None:
            logger.debug("Notification was last sent for episode: %s", last_episode_notified)
            released_episodes = released_episodes.filter(release_date__gt=last_episode_notified.release_date).order_by(
                "-release_date", "-season", "-episode"
            )

        logger.debug("Found released episodes: %s", released_episodes.count())

        if not released_episodes:
            logger.debug("Found no upcoming episodes, skipping show: %s", released_episodes.count())
            if show.is_show_fully_released():
                # Skip notifications for this show from now on
                show_subscription.final_notification_sent = True
                show_subscription.save()
            continue

        user = show_subscription.user
        value = show_subscription, list(released_episodes)
        media_items_per_user[user].append(value)

    logger.info("Found %s releases for %s users", len(media_items_per_user.keys()), len(media_items_per_user.values()))
    for user, subscription_media_item_list in media_items_per_user.items():
        _send_user_release_email(user, subscription_media_item_list)


@transaction.atomic
def _send_user_release_email(user, subscription_media_item_list: list[tuple[Subscription, list[MediaItem]]]):
    media_item_imdb_ids = []
    for subscription, media_items in subscription_media_item_list:
        media_item = subscription.media
        if media_item.media_type == MediaType.MOVIE or (
            media_item.media_type == MediaType.SHOW and media_item.is_show_fully_released()
        ):
            subscription.final_notification_sent = True

        subscription.last_notification_sent_at = timezone.now()
        subscription.last_notification_sent_for = media_items[0]
        media_item_imdb_ids.extend([media_item.imdb_id for media_item in media_items])
        subscription.save()

    logger.info(
        "Scheduling send_release_email task for user=%s and media_item_imdb_ids=%s",
        user.email,
        ",".join(media_item_imdb_ids),
    )
    send_release_email.s(user.pk, media_item_imdb_ids).apply_async(queue=CeleryQueues.MAILING)


@celery_app.task(soft_time_limit=1 * 60, time_limit=1.1 * 60)
def send_release_email(user_id, media_item_imdb_ids):
    user = UserModel.objects.get(pk=user_id)
    mail = ReleaseEmail(
        context={
            "user": user,
            "released_media_items": MediaItem.objects.filter(imdb_id__in=media_item_imdb_ids).order_by(
                "media_type", "release_date"
            ),
            "watchlist_url": urljoin(settings.APP_FRONTEND_URL, "/watchlist/"),
        }
    )
    logger.info("Sending email to %s", user.email)
    mail.send_mail(to=[user.email])
