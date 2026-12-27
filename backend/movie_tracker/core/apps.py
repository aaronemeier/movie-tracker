from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = "movie_tracker.core"
    label = "core"
    verbose_name = "Core"

    def ready(self) -> None:
        from os import getenv  # noqa: PLC0415

        from django.conf import settings  # noqa: PLC0415

        print(
            f"Using settings: DJANGO_SETTINGS_MODULE={getenv('DJANGO_SETTINGS_MODULE')} DEBUG={settings.DEBUG}, "
            f"DB_HOST={settings.DATABASES['default']['HOST']}, "
            f"DB_NAME={settings.DATABASES['default']['NAME']}"
        )
