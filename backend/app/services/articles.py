"""Shared query helpers for article listing endpoints."""

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session

from app.models import Article


def apply_search(query: Select, q: str | None) -> Select:
    """Case-insensitive substring search over title, summary and description.

    icontains() compiles to lower(col) LIKE lower(term) on every backend we
    target, and autoescape treats user-provided % and _ as literals. The
    deployment upgrade path is Postgres full-text search.
    """
    term = (q or "").strip()
    if not term:
        return query
    return query.where(
        or_(
            Article.title.icontains(term, autoescape=True),
            Article.summary.icontains(term, autoescape=True),
            Article.description.icontains(term, autoescape=True),
        )
    )


def fetch_page(db: Session, query: Select, page: int, page_size: int) -> tuple[list[Article], int]:
    """Order stories with images first, then newest-first, returning one page."""
    count_query = select(func.count()).select_from(query.order_by(None).subquery())
    total = db.scalar(count_query) or 0
    items = list(
        db.scalars(
            query.order_by(
                (Article.image_url.isnot(None) & (Article.image_url != "")).desc(),
                Article.published_at.desc().nullslast(),
                Article.id.desc(),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return items, total
