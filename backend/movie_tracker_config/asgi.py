import os
import sys
from pathlib import Path

from django.core.asgi import get_asgi_application

ROOT_DIR = Path(__file__).resolve(strict=True).parent.parent
sys.path.append(str(ROOT_DIR / "movie_tracker"))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "movie_tracker_config.settings.production")

application = get_asgi_application()
