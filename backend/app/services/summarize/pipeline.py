"""Batch summarization of pending articles."""

import logging
import time

from sqlalchemy import select

from app.core.config import settings
from app.db.session import SessionLocal
from app.models import Article, Category
from app.services.summarize import llm
from app.services.summarize.llm import LLMError, QuotaExceeded
from app.services.summarize.summarizer import (
    MAX_SUMMARY_CHARS,
    SummarizationError,
    summarize_article,
)

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3


def _apply_fallback(article: Article) -> None:
    """Never leave an empty card: fall back to the feed teaser, then the title."""
    article.summary = (article.description or article.title)[:MAX_SUMMARY_CHARS]
    article.status = "failed"


def summarize_pending(limit: int | None = None) -> dict[str, int]:
    """Summarize pending (or failed-and-retriable) articles.

    Every article gets the feed description (or title) as a fallback summary on
    failure, so the feed never shows an empty card. Generic failures consume one
    of MAX_ATTEMPTS retries. Provider quota exhaustion (429) does not consume
    retries — it aborts the rest of the batch so no further calls are wasted;
    the remaining articles are picked up by the next run.
    """
    stats = {"summarized": 0, "failed": 0, "processed": 0, "skipped_quota": 0}
    if not llm.is_configured():
        logger.warning(
            "summarize skipped: LLM not configured (set LLM_API_KEY, LLM_BASE_URL, LLM_MODEL)"
        )
        return stats

    max_articles = limit if limit is not None else settings.LLM_MAX_ARTICLES_PER_RUN
    db = SessionLocal()
    try:
        categories = list(db.scalars(select(Category)))
        articles = list(
            db.scalars(
                select(Article)
                .where(
                    Article.status.in_(("pending", "failed")),
                    Article.summarize_attempts < MAX_ATTEMPTS,
                )
                .order_by(Article.published_at.desc().nullslast(), Article.id)
                .limit(max_articles)
            )
        )
        logger.info("summarize run started: %d article(s) queued", len(articles))

        for index, article in enumerate(articles):
            stats["processed"] += 1
            try:
                summarize_article(article, article.source, categories)
                db.commit()
                stats["summarized"] += 1
            except QuotaExceeded as exc:
                # Environmental failure, not an article defect: apply the
                # fallback without burning a retry, then stop the batch.
                _apply_fallback(article)
                db.commit()
                remaining = len(articles) - index - 1
                stats["skipped_quota"] = remaining
                logger.warning(
                    "article=%s quota exhausted: %s - stopping batch, "
                    "%d article(s) left for the next run",
                    article.id,
                    exc,
                    remaining,
                )
                break
            except (LLMError, SummarizationError) as exc:
                article.summarize_attempts += 1
                _apply_fallback(article)
                db.commit()
                stats["failed"] += 1
                logger.warning(
                    "article=%s summarize failed (attempt %d): %s",
                    article.id,
                    article.summarize_attempts,
                    exc,
                )
            time.sleep(settings.LLM_REQUEST_DELAY_SECONDS)
    finally:
        db.close()

    logger.info(
        "summarize run finished: summarized=%d failed=%d processed=%d skipped_quota=%d",
        stats["summarized"],
        stats["failed"],
        stats["processed"],
        stats["skipped_quota"],
    )
    return stats
