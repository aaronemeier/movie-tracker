# ruff: noqa: F405
import datetime

from .base import *  # noqa

# STATIC
# -----------------------------------------------------------------------------
STORAGES["default"]["BACKEND"] = ("django.core.files.storage.InMemoryStorage",)

# CACHE
# -----------------------------------------------------------------------------
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.dummy.DummyCache",
    }
}

# SECURITY
# -----------------------------------------------------------------------------
AXES_ENABLED = False
SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"] = datetime.timedelta(days=30)
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# CELERY
# -----------------------------------------------------------------------------
CELERY_TASK_ALWAYS_EAGER = True
# Propagate exceptions (same as `.apply(throw=True)`)
CELERY_TASK_EAGER_PROPAGATES = True

# JWT
# -----------------------------------------------------------------------------
SIMPLE_JWT["SIGNING_KEY"] = "Secret1234$"
