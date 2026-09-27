from conftest import TestingSessionLocal
from sqlalchemy import select

from app.core.config import settings
from app.services.summarize import pipeline as summarize_pipeline
from app.services.summarize.llm import LLMError, QuotaExceeded


def seed_pending_article(db, categories, url="https://example.com/story", source=None):
    from app.models import Article
    from app.services.news.store import store_articles
    from app.services.news.urls import url_hash

    if source is None:
        from app.models import Source

        source = Source(
            name="Feed",
            type="rss",
            feed_url="https://example.com/rss",
            default_category_id=categories[0].id,
        )
        db.add(source)
        db.commit()
    store_articles(
        db,
        source,
        [
            {
                "title": "A headline",
                "url": url,
                "url_hash": url_hash(url),
                "description": "The teaser sentence.",
                "image_url": None,
                "published_at": None,
            }
        ],
    )
    return db.scalar(select(Article).where(Article.url == url))


def configure_pipeline(monkeypatch, summarize_fn):
    """Point the pipeline at a fake summarize_article, the test DB and a configured LLM."""
    monkeypatch.setattr(summarize_pipeline, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(summarize_pipeline.llm, "is_configured", lambda: True)
    monkeypatch.setattr(summarize_pipeline, "summarize_article", summarize_fn)
    monkeypatch.setattr(settings, "LLM_REQUEST_DELAY_SECONDS", 0.0)


def test_pending_article_becomes_summarized(db, categories, monkeypatch):
    article = seed_pending_article(db, categories)

    def fake_summarize(article, source, cats):
        article.summary = "An AI summary."
        article.category_id = cats[1].id
        article.keywords = '["news"]'
        article.status = "summarized"

    configure_pipeline(monkeypatch, fake_summarize)
    stats = summarize_pipeline.summarize_pending()

    assert stats == {"summarized": 1, "failed": 0, "processed": 1, "skipped_quota": 0}
    db.refresh(article)
    assert article.status == "summarized"
    assert article.summary == "An AI summary."


def test_failure_falls_back_to_description_and_retries_later(db, categories, monkeypatch):
    article = seed_pending_article(db, categories)

    def always_fails(article, source, cats):
        raise LLMError("provider down")

    configure_pipeline(monkeypatch, always_fails)
    stats = summarize_pipeline.summarize_pending()

    assert stats["failed"] == 1
    db.refresh(article)
    assert article.status == "failed"
    assert article.summary == "The teaser sentence."  # fallback keeps the feed working
    assert article.summarize_attempts == 1

    # Second run retries the failed article and succeeds.
    def succeeds(article, source, cats):
        article.summary = "Fixed summary."
        article.status = "summarized"

    monkeypatch.setattr(summarize_pipeline, "summarize_article", succeeds)
    stats = summarize_pipeline.summarize_pending()
    assert stats["summarized"] == 1
    db.refresh(article)
    assert article.status == "summarized"


def test_exhausted_articles_are_not_retried(db, categories, monkeypatch):
    article = seed_pending_article(db, categories)
    article.summarize_attempts = 3
    article.status = "failed"
    db.commit()

    calls = []

    def fake(article, source, cats):
        calls.append(article.id)
        article.status = "summarized"

    configure_pipeline(monkeypatch, fake)
    stats = summarize_pipeline.summarize_pending()
    assert stats["processed"] == 0
    assert calls == []


def test_summarized_articles_are_skipped(db, categories, monkeypatch):
    article = seed_pending_article(db, categories)
    article.status = "summarized"
    db.commit()

    configure_pipeline(monkeypatch, lambda a, s, c: None)
    stats = summarize_pipeline.summarize_pending()
    assert stats["processed"] == 0


def test_unconfigured_llm_skips_run(db, categories):
    # settings have empty LLM_* in tests, so the real is_configured() is False
    stats = summarize_pipeline.summarize_pending()
    assert stats == {"summarized": 0, "failed": 0, "processed": 0, "skipped_quota": 0}


def test_quota_exceeded_stops_batch_without_burning_attempts(db, categories, monkeypatch):
    from app.models import Source

    source = Source(
        name="Feed",
        type="rss",
        feed_url="https://example.com/rss",
        default_category_id=categories[0].id,
    )
    db.add(source)
    db.commit()
    first = seed_pending_article(db, categories, url="https://example.com/one", source=source)
    second = seed_pending_article(db, categories, url="https://example.com/two", source=source)

    calls = []

    def quota_dead(article, source, cats):
        calls.append(article.id)
        raise QuotaExceeded("quota exhausted")

    configure_pipeline(monkeypatch, quota_dead)
    stats = summarize_pipeline.summarize_pending()

    assert calls == [first.id]  # the second article was never attempted
    assert stats["processed"] == 1
    assert stats["skipped_quota"] == 1
    db.refresh(first)
    db.refresh(second)
    assert first.status == "failed"
    assert first.summary == "The teaser sentence."  # fallback still applied
    assert first.summarize_attempts == 0  # retries not consumed for quota errors
    assert second.status == "pending"
    assert second.summary is None
    assert second.summarize_attempts == 0
