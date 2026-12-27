import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "movie_tracker_config.settings.production")

app = Celery("movie_tracker")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
