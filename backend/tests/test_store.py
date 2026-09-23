from sqlalchemy import select

from app.models import Article, Source
from app.services.news.store import store_articles
from app.services.news.urls import url_hash


def make_article(url="https://example.com/story", **overrides):
    article = {
        "title": "A headline",
        "url": url,
        "url_hash": url_hash(url),
        "description": "A short teaser.",
        "image_url": None,
        "published_at": None,
    }
    article.update(overrides)
    return article


def make_source(db, categories):
    source = Source(
        name="Test Feed",
        type="rss",
        feed_url="https://example.com/rss",
        default_category_id=categories[0].id,
    )
    db.add(source)
    db.commit()
    return source


def test_insert_and_idempotent_refetch(db, categories):
    source = make_source(db, categories)
    assert store_articles(db, source, [make_article()]) == 1
    assert store_articles(db, source, [make_article()]) == 0
    assert len(list(db.scalars(select(Article)))) == 1


def test_normalized_equal_urls_dedup(db, categories):
    source = make_source(db, categories)
    tracked = make_article("https://example.com/s?utm_source=rss")
    clean = make_article("https://example.com/s")
    assert store_articles(db, source, [tracked]) == 1
    assert store_articles(db, source, [clean]) == 0


def test_duplicate_within_one_batch_collapsed(db, categories):
    source = make_source(db, categories)
    twice = [make_article(), make_article("https://example.com/story?utm_source=x")]
    assert store_articles(db, source, twice) == 1


def test_new_articles_are_pending_with_source_category(db, categories):
    source = make_source(db, categories)
    store_articles(db, source, [make_article()])
    article = db.scalars(select(Article)).one()
    assert article.status == "pending"
    assert article.summary is None
    assert article.category_id == categories[0].id
    assert article.source_id == source.id


def test_empty_batch_inserts_nothing(db, categories):
    source = make_source(db, categories)
    assert store_articles(db, source, []) == 0
    assert len(list(db.scalars(select(Article)))) == 0
