from django.contrib import admin

from .choices import MediaType
from .models import MediaItem, Subscription


@admin.register(MediaItem)
class MediaItemAdmin(admin.ModelAdmin):
    list_display = ("title_formatted", "imdb_id", "media_type", "release_date", "created_at", "updated_at")
    list_filter = ("media_type", "all_data_gathered", "created_at", "updated_at")
    readonly_fields = ("imdb_id", "created_at", "updated_at")
    search_fields = ("title", "imdb_id", "genre", "director", "writer", "actors")
    ordering = (
        "-created_at",
        "-updated_at",
    )

    @admin.display(description="Type")
    def media_type(self, obj):
        match obj.media_type:
            case MediaType.MOVIE:
                return "Movie"
            case MediaType.SHOW:
                return "Show"
            case MediaType.EPISODE:
                return "Episode"
        return "Unknown"

    def get_fieldsets(self, request, obj=None):
        fieldsets = (
            (
                None,
                {
                    "fields": (
                        "title",
                        "media_type",
                        "image_url",
                        "year_start",
                        "year_end",
                        "release_date",
                        "all_data_gathered",
                        "imdb_id",
                        "genre",
                        "director",
                        "writer",
                        "actors",
                        "plot",
                        "imdb_url",
                        "detail_url",
                    )
                },
            ),
            ("History", {"fields": ("created_at", "updated_at")}),
        )
        if obj is not None:
            if obj.media_type == MediaType.MOVIE:
                fieldsets[0][1]["fields"] += ("dvd_release_date",)

            elif obj.media_type == MediaType.SHOW:
                fieldsets[0][1]["fields"] += ("total_seasons",)

            elif obj.media_type == MediaType.EPISODE:
                fieldsets[0][1]["fields"] += ("show",)

        return fieldsets

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("show")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("subscription", "created_at", "updated_at")
    list_filter = ("created_at", "updated_at")
    fieldsets = [
        (
            None,
            {
                "fields": [
                    "user",
                    "media",
                    "last_notification_sent_for",
                    "last_notification_sent_at",
                    "final_notification_sent",
                    "imported_from_plex",
                ],
            },
        ),
        ("History", {"fields": ("created_at", "updated_at")}),
    ]
    search_fields = ("user__username", "media__title")
    ordering = ("-created_at",)

    @admin.display(description="Subscription")
    def subscription(self, obj: Subscription):
        return str(obj)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("user", "media")

    def has_change_permission(self, request, obj=None):
        return False
