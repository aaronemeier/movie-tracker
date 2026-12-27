import time
from contextlib import contextmanager

from celery.utils.log import get_task_logger
from django.conf import settings
from django.core.cache import caches

logger = get_task_logger(__name__)

LOCK_EXPIRATION = 60 * 10  # Lock expires in 10 minutes
CELERY_TASK_LOCK_CACHE = settings.CELERY_TASK_LOCK_CACHE


@contextmanager
def redis_lock(lock_id, oid, expires=LOCK_EXPIRATION):
    timeout_at = time.monotonic() + LOCK_EXPIRATION - 3
    cache = caches[CELERY_TASK_LOCK_CACHE]
    status = cache.add(lock_id, oid, expires)
    logger.info("Acquiring lock for lock_id=%s: %s", lock_id, "Successful" if status else "Failed")
    try:
        yield status
    finally:
        if time.monotonic() < timeout_at and status:
            logger.info("Releasing lock for lock_id=%s", lock_id)
            cache.delete(lock_id)
