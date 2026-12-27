import uuid
from urllib.parse import urljoin

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse

from movie_tracker.users.validators import UsernameValidator


class User(AbstractUser):
    username_validator: UsernameValidator = UsernameValidator()  # type: ignore
    username = models.CharField(
        "username",
        max_length=150,
        unique=True,
        help_text="Required. 150 characters or fewer. Letters, digits and ./_ only.",
        validators=[username_validator],
        error_messages={
            "unique": "A user with that username already exists.",
        },
    )
    email = models.EmailField("Email address", null=False, blank=False, unique=True)
    language = models.CharField(max_length=10, choices=settings.LANGUAGES, default=settings.LANGUAGES[0][0])
    send_notifications = models.BooleanField("Send Notifications", default=True, null=False, blank=True)
    send_daily_notifications = models.BooleanField("Send Daily Notifications", default=False, null=False, blank=True)
    calendar_enabled = models.BooleanField("Calendar Enabled", default=False, null=False, blank=True)
    calendar_uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    plex_watchlist_rss_url = models.URLField("Plex Watchlist RSS URL", blank=True, default="", max_length=500)

    class Meta:
        verbose_name = "user"
        verbose_name_plural = "users"

    def __str__(self) -> str:
        return f"{self.username} ({self.pk})"

    @property
    def calendar_url(self) -> str:
        return urljoin(
            settings.APP_BACKEND_URL,
            reverse("movie_tracker:calendar", kwargs={"uuid": str(self.calendar_uuid)}),
        )

    def delete(self, using=None, keep_parents=False):
        self.is_active = False
        self.save(update_fields=["is_active"])
