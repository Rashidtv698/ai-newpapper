"""Best-effort full-text extraction for article pages."""

import logging

import httpx
import trafilatura

logger = logging.getLogger(__name__)

FETCH_TIMEOUT = 15.0
MAX_TEXT_CHARS = 4000
USER_AGENT = "ai-newspaper/0.1 (+news aggregation learning project)"


def extract_article_text(url: str) -> str | None:
    """Download the article page and extract its main text.

    Returns None on any failure — callers fall back to the feed description.
    """
    try:
        response = httpx.get(
            url,
            timeout=FETCH_TIMEOUT,
            follow_redirects=True,
            headers={"User-Agent": USER_AGENT},
        )
        response.raise_for_status()
        text = trafilatura.extract(
            response.text,
            include_comments=False,
            include_tables=False,
            favor_recall=True,
        )
        if not text:
            return None
        return text[:MAX_TEXT_CHARS]
    except Exception:
        logger.debug("text extraction failed for %s", url, exc_info=True)
        return None
