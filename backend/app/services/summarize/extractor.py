"""Best-effort full-text and og:image extraction for article pages."""

import logging
from dataclasses import dataclass

import httpx
import trafilatura

logger = logging.getLogger(__name__)

FETCH_TIMEOUT = 15.0
MAX_TEXT_CHARS = 4000
USER_AGENT = "ai-newspaper/0.1 (+news aggregation learning project)"


@dataclass
class PageContent:
    text: str | None
    image: str | None


def fetch_page(url: str) -> PageContent:
    """Download the article page once; extract its main text and og:image.

    Both fields are best-effort: any failure yields None rather than raising,
    so callers can fall back to the feed description and RSS-provided images.
    """
    try:
        response = httpx.get(
            url,
            timeout=FETCH_TIMEOUT,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
        )
        response.raise_for_status()
    except Exception:
        logger.debug("page fetch failed for %s", url, exc_info=True)
        return PageContent(text=None, image=None)

    text = trafilatura.extract(
        response.text,
        include_comments=False,
        include_tables=False,
        favor_recall=True,
    )
    image = None
    try:
        metadata = trafilatura.extract_metadata(response.text)
        if metadata is not None:
            image = metadata.image
    except Exception:
        logger.debug("metadata extraction failed for %s", url, exc_info=True)

    return PageContent(text=text[:MAX_TEXT_CHARS] if text else None, image=image)


def extract_article_text(url: str) -> str | None:
    """Text-only convenience wrapper around fetch_page."""
    return fetch_page(url).text
