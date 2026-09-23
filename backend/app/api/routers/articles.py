from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Article
from app.schemas.article import ArticlePage

router = APIRouter()

DbSession = Annotated[Session, Depends(get_db)]


@router.get("/articles", response_model=ArticlePage)
def list_articles(
    db: DbSession,
    category_id: Annotated[int | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> ArticlePage:
    query = select(Article)
    if category_id is not None:
        query = query.where(Article.category_id == category_id)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    rows = db.scalars(
        query.order_by(Article.published_at.desc().nullslast(), Article.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return ArticlePage(items=list(rows), total=total, page=page, page_size=page_size)
