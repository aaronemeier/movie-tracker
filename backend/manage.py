#!/usr/bin/env python
import os
import sys
from pathlib import Path


def main():
    """Run administrative tasks."""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "movie_tracker_config.settings.production")

    try:
        from django.core.management import execute_from_command_line  # noqa: PLC0415

    except ImportError as e:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from e

    # This allows placement of Django apps within the "movie_tracker" namespace
    current_path = Path(__file__).parent.resolve()
    sys.path.append(str(current_path / "movie_tracker"))

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
