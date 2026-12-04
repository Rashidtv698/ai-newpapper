import calendar
import html
import logging
import re
from datetime import UTC, datetime
from typing import Any

import feedparser
import httpx

from app.models import Source
from app.services.news.urls import url_hash

logger = logging.getLogger(__name__)

FETCH_TIMEOUT = 20.0
MAX_ENTRIES_PER_FEED = 50
USER_AGENT = "ai-newspaper/0.1 (+news aggregation learning project)"

_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def _clean_text(value: str | None, limit: int) -> str | None:
    """Strip HTML tags, unescape entities and collapse whitespace."""
    if not value:
        return None
    text = _WS_RE.sub(" ", html.unescape(_TAG_RE.sub(" ", value))).strip()
    return text[:limit] or None


def _parse_published(entry: dict[str, Any]) -> datetime | None:
    # feedparser's *_parsed is a struct_time already converted to UTC.
    published = entry.get("published_parsed") or entry.get("updated_parsed")
    if published is None:
        return None
    try:
        return datetime.fromtimestamp(calendar.timegm(published), tz=UTC)
    except (OverflowError, ValueError):
        return None


def _extract_image(entry: dict[str, Any]) -> str | None:
    for media in [*entry.get("media_content", []), *entry.get("media_thumbnail", [])]:
        url = media.get("url")
        if url:
            return url
    for enclosure in entry.get("enclosures", []):
        if enclosure.get("type", "").startswith("image/") and enclosure.get("href"):
            return enclosure["href"]
    # Check if there's an img src tag in summary or description
    desc = entry.get("summary") or entry.get("description") or ""
    img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', str(desc))
    if img_match:
        return img_match.group(1)
    return None


def fetch_feed(source: Source, timeout: float = FETCH_TIMEOUT) -> list[dict[str, Any]]:
    """Fetch one RSS source and map its entries to plain article dicts.

    Raises on network/HTTP errors so the pipeline can isolate the failure to
    this single source.
    """
    response = httpx.get(
        source.feed_url,
        timeout=timeout,
        follow_redirects=True,
        headers={"User-Agent": USER_AGENT},
    )
    response.raise_for_status()
    feed = feedparser.parse(response.content)

    articles: list[dict[str, Any]] = []
    for entry in feed.entries[:MAX_ENTRIES_PER_FEED]:
        link = entry.get("link")
        title = _clean_text(entry.get("title"), limit=500)
        if not link or not title:
            continue
        articles.append(
            {
                "title": title,
                "url": link.strip(),
                "url_hash": url_hash(link),
                "description": _clean_text(entry.get("summary"), limit=2000),
                "image_url": _extract_image(entry),
                "published_at": _parse_published(entry),
            }
        )
    return articles
