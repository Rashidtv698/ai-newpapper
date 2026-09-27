from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Article
from app.schemas.article import ArticleOut, ArticlePage
from app.services.articles import apply_search, fetch_page

router = APIRouter()

DbSession = Annotated[Session, Depends(get_db)]

ArticleStatus = Literal["pending", "summarized", "failed"]


@router.get("/articles", response_model=ArticlePage)
def list_articles(
    db: DbSession,
    category_id: Annotated[int | None, Query()] = None,
    q: Annotated[str | None, Query()] = None,
    status_filter: Annotated[ArticleStatus | None, Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> ArticlePage:
    """Browse all articles (optionally by pipeline status, category or search term)."""
    query = select(Article)
    if category_id is not None:
        query = query.where(Article.category_id == category_id)
    if status_filter is not None:
        query = query.where(Article.status == status_filter)
    query = apply_search(query, q)
    items, total = fetch_page(db, query, page, page_size)
    return ArticlePage(items=items, total=total, page=page, page_size=page_size)


@router.get("/articles/{article_id}", response_model=ArticleOut)
def get_article(article_id: int, db: DbSession) -> Article:
    article = db.get(Article, article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")
    return article
