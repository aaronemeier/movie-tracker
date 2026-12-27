from __future__ import annotations

import re
from collections.abc import Iterable

import requests
from django.conf import settings

_IMDB_RE = re.compile(r"^tt\d+$")
TIMEOUT = 15


def map_tvdb_ids_to_imdb_ids(
    tvdb_ids: Iterable[int | str],
    *,
    timeout: int = TIMEOUT,
    session: requests.Session | None = None,
) -> dict[str, str | None]:
    # Normalize and de-duplicate numeric IDs to minimize API calls
    all_ids = [str(i).strip() for i in tvdb_ids]
    unique_numeric: set[str] = set()
    for current_id in all_ids:
        if current_id.isdigit() and current_id not in unique_numeric:
            unique_numeric.add(current_id)

    session = session or requests.Session()
    raw_map: dict[str, str | None] = {}
    for tvdb in unique_numeric:
        imdb = _tmdb_lookup_imdb_by_tvdb(tvdb, session, timeout)
        raw_map[tvdb] = imdb if imdb and _IMDB_RE.match(imdb) else None

    result: dict[str, str | None] = {}
    for original in all_ids:
        result[original] = raw_map.get(original) if original.isdigit() else None
    return result


def _tmdb_lookup_imdb_by_tvdb(
    tvdb: str,
    session: requests.Session,
    timeout: int,
) -> str | None:
    """Return imdb_id for a tvdb_id via TMDB"""
    base = "https://api.themoviedb.org/3"

    # Find TMDB tv id by TVDB id
    find_url = f"{base}/find/{tvdb}"
    params = {"api_key": settings.TMDB_API_KEY, "external_source": "tvdb_id"}
    try:
        request = session.get(find_url, params=params, timeout=timeout)
        request.raise_for_status()
        response = request.json()

    except requests.RequestException:
        return None

    tv_results = response.get("tv_results") or []
    if not tv_results:
        return None

    tv_id = tv_results[0].get("id")
    if not isinstance(tv_id, int):
        return None

    # Get external ids for the show
    ext_url = f"{base}/tv/{tv_id}/external_ids"
    try:
        request = session.get(ext_url, params={"api_key": settings.TMDB_API_KEY}, timeout=timeout)
        request.raise_for_status()
        response = request.json()
        return response.get("imdb_id") or None

    except requests.RequestException:
        return None
