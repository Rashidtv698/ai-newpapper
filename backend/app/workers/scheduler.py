"""Background worker entrypoint.

Runs the news pipeline on a schedule. Start with:

    python -m app.workers.scheduler
"""

import logging
from datetime import UTC, datetime

from apscheduler.schedulers.blocking import BlockingScheduler

from app.core.config import settings
from app.services.news.pipeline import fetch_all
from app.services.summarize.pipeline import summarize_pending

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


def fetch_news() -> None:
    """Fetch, deduplicate and store new articles from every active source."""
    fetch_all()


def summarize_news() -> None:
    """Summarize pending articles (skips itself with a warning if unconfigured)."""
    summarize_pending()


def heartbeat() -> None:
    logger.info("worker alive")


def main() -> None:
    scheduler = BlockingScheduler(timezone="UTC")
    scheduler.add_job(
        fetch_news,
        "interval",
        minutes=settings.NEWS_FETCH_INTERVAL_MINUTES,
        next_run_time=datetime.now(UTC),
    )
    scheduler.add_job(
        summarize_news,
        "interval",
        minutes=settings.LLM_SUMMARIZE_INTERVAL_MINUTES,
        next_run_time=datetime.now(UTC),
    )
    scheduler.add_job(heartbeat, "interval", minutes=5)
    logger.info(
        "Worker started (fetch every %s min, summarize every %s min)",
        settings.NEWS_FETCH_INTERVAL_MINUTES,
        settings.LLM_SUMMARIZE_INTERVAL_MINUTES,
    )
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Worker stopped")


if __name__ == "__main__":
    main()
