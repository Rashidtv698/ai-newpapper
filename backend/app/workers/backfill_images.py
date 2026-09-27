"""Backfill og:image for stored articles that have no image URL.

    python -m app.workers.backfill_images [limit]

Feeds like ESPN, TechCrunch, CNBC and Al Jazeera publish no image in their RSS;
the article page's og:image fills the gap. No LLM is involved and article
statuses are untouched. Safe to re-run until coverage is complete.
"""

import logging
import sys
import time

from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import Article
from app.services.summarize.extractor import fetch_page

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

FETCH_DELAY_SECONDS = 0.5


def backfill_images(limit: int = 50) -> tuple[int, int]:
    """Update image_url on up to ``limit`` imageless articles. Returns (updated, attempted)."""
    db = SessionLocal()
    try:
        articles = list(
            db.scalars(
                select(Article)
                .where(Article.image_url.is_(None))
                .order_by(Article.fetched_at.desc())
                .limit(limit)
            )
        )
        logger.info("backfill started: %d article(s) without images", len(articles))
        updated = 0
        for article in articles:
            page = fetch_page(article.url)
            if page.image:
                article.image_url = page.image
                db.commit()
                updated += 1
            time.sleep(FETCH_DELAY_SECONDS)
        logger.info("backfill finished: updated %d of %d", updated, len(articles))
        return updated, len(articles)
    finally:
        db.close()


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    updated, attempted = backfill_images(limit)
    remaining_db = SessionLocal()
    try:
        remaining = remaining_db.scalar(
            select(func.count()).select_from(Article).where(Article.image_url.is_(None))
        )
    finally:
        remaining_db.close()
    print(f"Added og:image to {updated} of {attempted} article(s) attempted")
    print(f"{remaining} article(s) still without an image - re-run to continue")
