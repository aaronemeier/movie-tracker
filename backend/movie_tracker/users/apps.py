from django.apps import AppConfig


class UsersConfig(AppConfig):
    name = "movie_tracker.users"
    label = "users"
    verbose_name = "Users"

    def ready(self) -> None:
        try:
            import movie_tracker.users.signals  # noqa
        except ImportError:
            pass
