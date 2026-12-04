from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Article, Source


def store_articles(db: Session, source: Source, articles: list[dict[str, Any]]) -> int:
    """Insert articles whose url_hash is not stored yet. Returns the number inserted.

    Idempotent: re-fetching the same feed can never create duplicates, and a
    duplicate url_hash within a single batch is also collapsed.
    """
    if not articles:
        return 0

    incoming: dict[str, dict[str, Any]] = {article["url_hash"]: article for article in articles}
    existing = set(
        db.scalars(select(Article.url_hash).where(Article.url_hash.in_(incoming.keys())))
    )

    new_articles = [
        Article(
            title=article["title"],
            description=article.get("description"),
            url=article["url"],
            url_hash=url_hash_value,
            image_url=article.get("image_url"),
            source_id=source.id,
            category_id=source.default_category_id,
            language=getattr(source, "language", "en"),
            published_at=article.get("published_at"),
            status="pending",
        )
        for url_hash_value, article in incoming.items()
        if url_hash_value not in existing
    ]
    if new_articles:
        db.add_all(new_articles)
        db.commit()
    return len(new_articles)
