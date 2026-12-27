from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime
from email.utils import parsedate_to_datetime

import requests
from django.conf import settings


@dataclass(frozen=True)
class RSSEnclosureDTO:
    url: str
    type: str | None = None
    length: int | None = None


@dataclass(frozen=True)
class RSSImageDTO:
    url: str
    title: str | None = None
    link: str | None = None


@dataclass(frozen=True)
class RSSItemDTO:
    title: str | None = None
    link: str | None = None
    description: str | None = None
    pub_date: datetime | None = None
    guid: str | None = None
    categories: list[str] = field(default_factory=list)
    enclosure: RSSEnclosureDTO | None = None


@dataclass(frozen=True)
class RSSChannelDTO:
    title: str | None = None
    link: str | None = None
    description: str | None = None
    language: str | None = None
    last_build_date: datetime | None = None
    image: RSSImageDTO | None = None
    items: list[RSSItemDTO] = field(default_factory=list)


@dataclass(frozen=True)
class RSSFeedDTO:
    channel: RSSChannelDTO


TIMEOUT = 15


def get_watch_list_items(url: str, timeout: int = TIMEOUT) -> list[RSSItemDTO]:
    xml_bytes = _fetch_rss_url_content(url, timeout=timeout)
    feed = _parse_rss(xml_bytes)
    return feed.channel.items


def _fetch_rss_url_content(url: str, timeout: int = TIMEOUT) -> bytes:
    headers = {"User-Agent": f"movie-tracker/1.0 (+{settings.APP_FRONTEND_URL})"}
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        return resp.content
    except requests.RequestException as e:
        raise RuntimeError(f"Failed to fetch RSS URL: {e}") from e


def _parse_rss(xml_bytes: bytes) -> RSSFeedDTO:
    root = ET.fromstring(xml_bytes)

    # Expecting <rss><channel>...</channel></rss>
    channel_el = root.find("channel") if root.tag.lower().endswith("rss") else root.find("rss/channel")
    if channel_el is None:
        # Try a generic search as a fallback
        channel_el = root.find(".//channel")

    if channel_el is None:
        raise ValueError("Invalid RSS: <channel> element not found")

    # Channel level fields
    ch_title = _get_text(channel_el, "title")
    ch_link = _get_text(channel_el, "link")
    ch_desc = _get_text(channel_el, "description")
    ch_lang = _get_text(channel_el, "language")
    ch_last_build = _parse_rfc822(_get_text(channel_el, "lastBuildDate"))

    # Optional image
    image_el = channel_el.find("image")
    image: RSSImageDTO | None = None
    if image_el is not None:
        img_url = _get_text(image_el, "url")
        if img_url:
            image = RSSImageDTO(
                url=img_url,
                title=_get_text(image_el, "title"),
                link=_get_text(image_el, "link"),
            )

    items: list[RSSItemDTO] = []
    for item_el in channel_el.findall("item"):
        title = _get_text(item_el, "title")
        link = _get_text(item_el, "link")
        description = _get_text(item_el, "description")
        pub_date = _parse_rfc822(_get_text(item_el, "pubDate"))
        guid = _get_text(item_el, "guid")

        # Categories
        cats: list[str] = []
        for cat_el in item_el.findall("category"):
            if cat_el.text:
                txt = cat_el.text.strip()
                if txt:
                    cats.append(txt)

        # Enclosure (poster, media, etc.)
        enc_el = item_el.find("enclosure")
        enclosure: RSSEnclosureDTO | None = None
        if enc_el is not None and enc_el.get("url"):
            length_val = enc_el.get("length")
            enclosure = RSSEnclosureDTO(
                url=enc_el.get("url", ""),
                type=enc_el.get("type"),
                length=int(length_val) if length_val and length_val.isdigit() else None,
            )

        items.append(
            RSSItemDTO(
                title=title,
                link=link,
                description=description,
                pub_date=pub_date,
                guid=guid,
                categories=cats,
                enclosure=enclosure,
            )
        )

    channel = RSSChannelDTO(
        title=ch_title,
        link=ch_link,
        description=ch_desc,
        language=ch_lang,
        last_build_date=ch_last_build,
        image=image,
        items=items,
    )
    return RSSFeedDTO(channel=channel)


def _get_text(parent: ET.Element, tag: str) -> str | None:
    child = parent.find(tag)
    if child is not None and child.text is not None:
        text = child.text.strip()
        return text if text else None
    return None


def _parse_rfc822(dt: str | None) -> datetime | None:
    if not dt:
        return None
    try:
        return parsedate_to_datetime(dt)

    except Exception:  # noqa
        return None
