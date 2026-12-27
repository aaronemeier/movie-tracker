import datetime
import json
from pathlib import Path
from urllib.parse import urlencode

from django.utils import timezone

ROOT_DIR = Path(__file__).resolve(strict=True).parent
RESOURCES_DIR = ROOT_DIR / "resources"


def read_resource_content(file_name) -> str:
    file_path = str(RESOURCES_DIR / file_name)
    with open(file_path) as f:
        content = f.read()
    return content


def get_resources_content_dict(file_name) -> dict:
    raw_content = read_resource_content(file_name)
    return json.loads(raw_content)


def datetime_is_within_the_last_hour(value) -> bool:
    return timezone.now() - datetime.timedelta(hours=1) < value < timezone.now()


def url_with_querystring(path, **kwargs) -> str:
    return f"{path}?{urlencode(kwargs)}"
