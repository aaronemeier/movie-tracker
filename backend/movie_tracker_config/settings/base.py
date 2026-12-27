from datetime import timedelta
from pathlib import Path

import environ

from movie_tracker_config import build_config

ROOT_DIR = Path(__file__).resolve(strict=True).parent.parent.parent
APPS_DIR = ROOT_DIR / "movie_tracker"
ENV_FILE = ROOT_DIR / ".env"

env = environ.Env()

if ENV_FILE.exists():
    print(f"Loading .env configuration from: {ENV_FILE}")
    env.read_env(str(ROOT_DIR / ".env"))

# APP
# -----------------------------------------------------------------------------
APP_NAME = "Movie Tracker"
APP_NAME_SHORT = "movie_tracker"
APP_SUPPORT_EMAIL = env.str("APP_SUPPORT_EMAIL", default="support@example.com")
APP_FRONTEND_DOMAIN = env.str("APP_FRONTEND_DOMAIN", "localhost:3000")
APP_BACKEND_DOMAIN = env.str("APP_BACKEND_DOMAIN", "localhost:8000")
APP_FRONTEND_URL = env.str("APP_FRONTEND_URL", f"http://{APP_FRONTEND_DOMAIN}/")  # noqa
APP_BACKEND_URL = env.str("APP_BACKEND_URL", f"http://{APP_BACKEND_DOMAIN}/")  # noqa
APP_VERSION = build_config.VERSION
APP_INSTANCE_NAME = env.str("APP_INSTANCE_NAME", default="movie_tracker_local")


# GENERAL
# -----------------------------------------------------------------------------
DEBUG = env.bool("DJANGO_DEBUG", False)
TIME_ZONE = "UTC"
LANGUAGE_CODE = "en"
LANGUAGES = [
    ("en", "English"),
    ("de", "German"),
]
USE_I18N = True
USE_TZ = True
LOCALE_PATHS = [str(ROOT_DIR / "locale")]
SECRET_KEY = env.str("DJANGO_SECRET_KEY", default="secret")
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["*"])
CSRF_TRUSTED_ORIGINS = env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=["http://localhost:8000"])

# CORS
# -----------------------------------------------------------------------------
CORS_ORIGIN_ALLOW_ALL = env.bool("DJANGO_CORS_ORIGIN_ALLOW_ALL", False)
CORS_ALLOWED_ORIGINS = env.list("DJANGO_CORS_ALLOWED_ORIGINS", default=["http://localhost:4200"])

# DATABASES
# -----------------------------------------------------------------------------
# Using BigAutoField for default PKs, because this will be the default in the future
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
DATABASES = {"default": env.db("DATABASE_URL", default="postgres://postgres:postgres@localhost/postgres")}
DATABASES["default"]["ATOMIC_REQUESTS"] = True

# URLS
# -----------------------------------------------------------------------------
ROOT_URLCONF = "movie_tracker_config.urls"
WSGI_APPLICATION = "movie_tracker_config.wsgi.application"
ASGI_APPLICATION = "movie_tracker_config.asgi.application"

# APPS
# -----------------------------------------------------------------------------
DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]
THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework.authtoken",
    "rest_framework_simplejwt.token_blacklist",
    "corsheaders",
    "axes",
    "drf_spectacular",
    "django_celery_results",
    "django_celery_beat",
]
LOCAL_APPS = [
    "movie_tracker.core.apps.CoreConfig",
    "movie_tracker.authentication.apps.AuthenticationConfig",
    "movie_tracker.users.apps.UsersConfig",
    "movie_tracker.media.apps.MediaConfig",
]
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# AUTHENTICATION
# -----------------------------------------------------------------------------
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesBackend",
    "django.contrib.auth.backends.ModelBackend",
    "movie_tracker.authentication.auth.EmailOrUsernameAuthenticationBackend",
]
AUTH_USER_MODEL = "users.User"

# PASSWORDS
# -----------------------------------------------------------------------------
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# MIDDLEWARE
# -----------------------------------------------------------------------------
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "axes.middleware.AxesMiddleware",
    "django.middleware.locale.LocaleMiddleware",
]

# STATIC
# -----------------------------------------------------------------------------
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
STATIC_HOST = env.str("DJANGO_STATIC_HOST", "")  # CDN Host
STATIC_ROOT = str(ROOT_DIR / "staticfiles")
STATIC_URL = f"{STATIC_HOST}/assets/static/"
STATICFILES_DIRS = [str(APPS_DIR / "static")]
STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]

# MEDIA
# -----------------------------------------------------------------------------
MEDIA_ROOT = str(ROOT_DIR / "mediafiles")
MEDIA_URL = "/assets/media/"

# TEMPLATES
# -----------------------------------------------------------------------------
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [str(APPS_DIR / "templates")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# EMAIL
# -----------------------------------------------------------------------------
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_TIMEOUT = 5
DEFAULT_FROM_EMAIL = env.str("DEFAULT_FROM_EMAIL", "root@localhost")
EMAIL_CONFIG = env.email("DJANGO_EMAIL_URL", default="smtp://username:password@localhost/")
EMAIL_HOST = EMAIL_CONFIG["EMAIL_HOST"]
EMAIL_HOST_USER = EMAIL_CONFIG["EMAIL_HOST_USER"]
EMAIL_HOST_PASSWORD = EMAIL_CONFIG["EMAIL_HOST_PASSWORD"]
EMAIL_PORT = EMAIL_CONFIG["EMAIL_PORT"]
EMAIL_USE_TLS = EMAIL_CONFIG.get("EMAIL_USE_TLS", False)

# ADMIN
# -----------------------------------------------------------------------------
ADMIN_URL = env.str("DJANGO_ADMIN_URL", "admin") + "/"
ADMINS = [
    (
        env.str("DJANGO_ADMIN_NAME", default="Administrator"),
        env.str("DJANGO_ADMIN_EMAIL", default="support@example.com"),
    )
]
MANAGERS = ADMINS

# LOGGING
# -----------------------------------------------------------------------------
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        }
    },
    "handlers": {
        "console": {"level": "DEBUG", "class": "logging.StreamHandler", "formatter": "verbose"},
    },
    "root": {"level": "INFO", "handlers": ["console"], "propagate": False},
    "loggers": {
        "django": {
            "level": env.str("DJANGO_LOG_LEVEL", default="WARNING"),
            "handlers": ["console"],
            "propagate": False,
        },
        "movie_tracker": {
            "handlers": ["console"],
            "level": env.str("APP_LOG_LEVEL", default="WARNING"),
            "propagate": False,
        },
        "celery": {
            "handlers": ["console"],
            "level": env.str("DJANGO_LOG_LEVEL", default="WARNING"),
            "propagate": False,
        },
        "django.db.backends": {
            "handlers": ["console"],
            "level": env.str("DJANGO_LOG_LEVEL_DATABASE", default="WARNING"),
            "propagate": False,
        },
    },
}

# REST_FRAMEWORK
# -----------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.IsAuthenticated",
        "rest_framework.permissions.AllowAny",
    ),
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        # Necessary for Swagger (User can just log in by first login in Django Admin)
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ),
    "TEST_REQUEST_DEFAULT_FORMAT": "json",
    "DEFAULT_PAGINATION_CLASS": "movie_tracker.core.pagination.NoLinksPageNumberPagination",
    "PAGE_SIZE": 30,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.ScopedRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": None,
        "user": None,
        "search": None if DEBUG else "1000/day",
        "users.reset_password": "3/hour",
        "users.resend_activation": "3/hour",
        "users.sync_plex_watchlist": "2/minute",
    },
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_VERSIONING_CLASS": "rest_framework.versioning.NamespaceVersioning",
    "EXCEPTION_HANDLER": "movie_tracker.core.exceptions.exception_handler",
}
handler500 = "rest_framework.exceptions.server_error"
handler400 = "rest_framework.exceptions.bad_request"

# CELERY
# -----------------------------------------------------------------------------
CELERY_TIMEZONE = TIME_ZONE
CELERY_BROKER_URL = env.cache("CELERY_BROKER_URL", default="redis://")
CELERY_RESULT_BACKEND = "django-db"
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_EXTENDED = True
CELERY_RESULT_SERIALIZER = "json"
CELERY_TASK_TIME_LIMIT = 5 * 60
CELERY_TASK_SOFT_TIME_LIMIT = 60
CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"
CELERY_CACHE_BACKEND = "django-cache"
CELERY_TASK_TRACK_STARTED = True
CELERY_RESULT_EXPIRES = timedelta(days=5) if DEBUG else timedelta(days=30)
CELERY_TASK_LOCK_CACHE = "default"
CELERY_ENABLE_SCHEDULED_TASKS = env.bool("CELERY_ENABLE_SCHEDULED_TASKS", default=True)
CELERY_BROKER_TRANSPORT_OPTIONS = {"global_keyprefix": f"{APP_INSTANCE_NAME}:"}

# CACHES
DJANGO_CACHE_URL = env.cache("CELERY_BROKER_URL", default="redis://")
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": DJANGO_CACHE_URL["LOCATION"],
        "KEY_PREFIX": env.str("DJANGO_CACHE_KEY_PREFIX", default=f"{APP_INSTANCE_NAME}_cache:"),
    }
}


# SPECTACULAR
# -----------------------------------------------------------------------------
SPECTACULAR_SETTINGS = {
    "TITLE": APP_NAME + " API",
    "DESCRIPTION": "API Documentation for " + APP_NAME,
    "VERSION": APP_VERSION,
    "CONTACT": APP_SUPPORT_EMAIL,
    # Login is possible after authenticating to Django Admin
    "SERVE_PERMISSIONS": ["rest_framework.permissions.IsAdminUser"],
}

# AXES
# -----------------------------------------------------------------------------
AXES_ENABLED = False
AXES_FAILURE_LIMIT = 10
AXES_COOLOFF_TIME = 10
AXES_ONLY_ADMIN_SITE = True
AXES_LOCKOUT_TEMPLATE = "axes/lockout.html"
AXES_VERBOSE = False
AXES_IPWARE_META_PRECEDENCE_ORDER = [
    "HTTP_X_FORWARDED_FOR",
    "REMOTE_ADDR",
]


# JWT
# -----------------------------------------------------------------------------
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(seconds=2) if DEBUG else timedelta(hours=4),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
    "UPDATE_LAST_LOGIN": True,
    "SIGNING_KEY": env.str("JWT_KEY", SECRET_KEY),
}

# OMDB
# -----------------------------------------------------------------------------
OMDB_API_KEY = env.str("OMDB_API_KEY", "secret")
OMDB_TIMEOUT = 5

# TMDB
# -----------------------------------------------------------------------------
TMDB_API_KEY = env.str("TMDB_API_KEY", default="")
