from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Article, User
from app.schemas.article import ArticlePage
from app.services.articles import apply_search, fetch_page

router = APIRouter()

CurrentUser = Annotated[User, Depends(get_current_user)]
DbSession = Annotated[Session, Depends(get_db)]


@router.get("/feed", response_model=ArticlePage)
def personalized_feed(
    current_user: CurrentUser,
    db: DbSession,
    q: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> ArticlePage:
    """The user's personalized newspaper: summarized articles from their categories."""
    category_ids = [category.id for category in current_user.categories]
    query = select(Article).where(
        Article.status == "summarized",
        Article.category_id.in_(category_ids),
    )
    query = apply_search(query, q)
    items, total = fetch_page(db, query, page, page_size)
    return ArticlePage(items=items, total=total, page=page, page_size=page_size)
