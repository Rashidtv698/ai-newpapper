from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category


def get_categories_by_ids(db: Session, category_ids: list[int]) -> list[Category]:
    """Return the categories whose ids appear in ``category_ids`` (deduplicated)."""
    if not category_ids:
        return []
    return list(db.scalars(select(Category).where(Category.id.in_(set(category_ids)))))
