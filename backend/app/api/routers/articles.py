from datetime import UTC
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Article
from app.schemas.article import ArticleOut, ArticlePage
from app.services.articles import apply_search, fetch_page
from app.services.summarize.extractor import fetch_page as extract_page_content

router = APIRouter()

DbSession = Annotated[Session, Depends(get_db)]

ArticleStatus = Literal["pending", "summarized", "failed"]


@router.get("/articles", response_model=ArticlePage)
def list_articles(
    db: DbSession,
    category_id: Annotated[int | None, Query()] = None,
    lang: Annotated[str | None, Query()] = None,
    q: Annotated[str | None, Query()] = None,
    status_filter: Annotated[ArticleStatus | None, Query(alias="status")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> ArticlePage:
    """Browse all articles (optionally by pipeline status, category, language or search term)."""
    query = select(Article)
    if lang is not None:
        query = query.where(Article.language == lang)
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


@router.get("/articles/{article_id}/content")
def get_article_content(article_id: int, db: DbSession):
    article = db.get(Article, article_id)
    if article is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")

    paragraphs: list[str] = []
    image = article.image_url

    try:
        extracted = extract_page_content(article.url)
        if extracted.text:
            raw_paras = [p.strip() for p in extracted.text.split("\n") if len(p.strip()) > 30]
            filtered = [
                p
                for p in raw_paras
                if not any(
                    bad in p.lower()
                    for bad in (
                        "copyright",
                        "all rights reserved",
                        "subscribe to",
                        "terms of service",
                        "privacy policy",
                        "sign up for",
                    )
                )
            ]
            paragraphs = filtered[:18]
        if not image and extracted.image:
            image = extracted.image
            article.image_url = extracted.image
            db.commit()
    except Exception:
        pass

    if not paragraphs:
        if article.description:
            paragraphs = [article.description]
        elif article.summary:
            paragraphs = [article.summary]

    return {
        "id": article.id,
        "title": article.title,
        "summary": article.summary,
        "description": article.description,
        "url": article.url,
        "image_url": image,
        "source": article.source.name if article.source else "News Wire",
        "category": article.category.name if article.category else None,
        "published_at": (
            article.published_at.replace(tzinfo=UTC).isoformat() if article.published_at else None
        ),
        "paragraphs": paragraphs,
    }
