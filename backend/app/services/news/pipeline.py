import logging

from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import Source
from app.services.news.rss import fetch_feed
from app.services.news.store import store_articles

logger = logging.getLogger(__name__)


def fetch_all() -> dict[str, int]:
    """Fetch every active source once and store new articles.

    A failing source is logged and skipped; it never stops the run. Returns
    inserted counts per source name (-1 marks a failed source).
    """
    stats: dict[str, int] = {}
    db = SessionLocal()
    try:
        sources = list(db.scalars(select(Source).where(Source.is_active)))
        logger.info("pipeline run started: %d active sources", len(sources))
        for source in sources:
            try:
                articles = fetch_feed(source)
                inserted = store_articles(db, source, articles)
                stats[source.name] = inserted
                logger.info(
                    "source=%s fetched=%d inserted=%d",
                    source.name,
                    len(articles),
                    inserted,
                )
            except Exception:
                logger.exception("source=%s fetch failed", source.name)
                stats[source.name] = -1
    finally:
        db.close()
    return stats
