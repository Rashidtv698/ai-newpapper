from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Article, Category, User
from app.schemas.article import ArticlePage
from app.schemas.feed import CategoryCount, FeedCounts
from app.services.articles import apply_search, fetch_page

router = APIRouter()

CurrentUser = Annotated[User, Depends(get_current_user)]
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/feed", response_model=ArticlePage)
def personalized_feed(
    current_user: CurrentUser,
    db: DbSession,
    q: Annotated[str | None, Query()] = None,
    category_id: Annotated[int | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> ArticlePage:
    """The user's personalized newspaper: summarized articles from their categories.

    ``category_id`` narrows the feed to one of the user's categories; asking
    for a category the user does not follow simply yields an empty feed.
    """
    category_ids = [category.id for category in current_user.categories]
    query = select(Article).where(
        Article.status == "summarized",
        Article.category_id.in_(category_ids),
    )
    if category_id is not None:
        query = query.where(Article.category_id == category_id)
    query = apply_search(query, q)
    items, total = fetch_page(db, query, page, page_size)
    return ArticlePage(items=items, total=total, page=page, page_size=page_size)


@router.get("/feed/counts", response_model=FeedCounts)
def feed_counts(current_user: CurrentUser, db: DbSession) -> FeedCounts:
    """Summarized-article counts per category, for the feed tab badges."""
    followed_ids = {category.id for category in current_user.categories}
    counts: dict[int | None, int] = dict(
        db.execute(
            select(Article.category_id, func.count())
            .where(Article.status == "summarized")
            .group_by(Article.category_id)
        ).all()
    )
    categories = [
        CategoryCount(
            id=category.id,
            slug=category.slug,
            name=category.name,
            followed=category.id in followed_ids,
            count=counts.get(category.id, 0),
        )
        for category in db.scalars(select(Category).order_by(Category.id))
    ]
    followed_total = sum(entry.count for entry in categories if entry.followed)
    return FeedCounts(
        total=sum(entry.count for entry in categories),
        followed_total=followed_total,
        categories=categories,
    )
