from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Article, Category, User
from app.schemas.article import ArticlePage
from app.schemas.category import CategoryOut
from app.services.articles import apply_search, fetch_page

router = APIRouter()

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: DbSession) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.id)))


@router.get("/categories/{category_id}/articles", response_model=ArticlePage)
def browse_category(
    category_id: int,
    db: DbSession,
    current_user: CurrentUser,
    lang: Annotated[str | None, Query()] = None,
    q: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> ArticlePage:
    """Browse summarized articles of any category, followed or not."""
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    query = select(Article).where(
        Article.status == "summarized",
        Article.category_id == category_id,
    )
    if lang is not None:
        query = query.where(Article.language == lang)
    query = apply_search(query, q)
    items, total = fetch_page(db, query, page, page_size)
    return ArticlePage(items=items, total=total, page=page, page_size=page_size)
