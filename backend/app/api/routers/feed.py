from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import Article, Category, Source, User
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
    lang: Annotated[str | None, Query()] = None,
    category_id: Annotated[int | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=50)] = 20,
) -> ArticlePage:
    """The user's personalized newspaper: summarized articles from their categories."""
    category_ids = [category.id for category in current_user.categories]
    query = select(Article).where(
        Article.status == "summarized",
        Article.category_id.in_(category_ids),
    )
    if lang is not None:
        query = query.where(Article.language == lang)
    if category_id is not None:
        query = query.where(Article.category_id == category_id)
    query = apply_search(query, q)
    items, total = fetch_page(db, query, page, page_size)
    return ArticlePage(items=items, total=total, page=page, page_size=page_size)


@router.get("/feed/counts", response_model=FeedCounts)
def feed_counts(
    current_user: CurrentUser,
    db: DbSession,
    lang: Annotated[str | None, Query()] = None,
) -> FeedCounts:
    """Summarized-article counts per category, for the feed tab badges."""
    followed_ids = {category.id for category in current_user.categories}
    query = select(Article.category_id, func.count()).where(Article.status == "summarized")
    if lang is not None:
        query = query.where(Article.language == lang)

    counts: dict[int | None, int] = dict(db.execute(query.group_by(Article.category_id)).all())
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


@router.get("/feed/languages")
def feed_languages(db: DbSession):
    """Available language editions with summarized article counts."""
    counts = dict(
        db.execute(
            select(Article.language, func.count())
            .where(Article.status == "summarized")
            .group_by(Article.language)
        ).all()
    )
    names = {
        "en": ("English", "English"),
        "ml": ("Malayalam", "മലയാളം"),
        "hi": ("Hindi", "हिन्दी"),
        "ta": ("Tamil", "தமிழ்"),
        "te": ("Telugu", "తెలుగు"),
        "bn": ("Bengali", "বাংলা"),
    }
    return [
        {
            "code": code,
            "name": names.get(code, (code.upper(), code.upper()))[0],
            "native_name": names.get(code, (code.upper(), code.upper()))[1],
            "count": counts.get(code, 0),
        }
        for code in ["en", "ml", "hi", "ta"]
    ]


@router.post("/feed/refresh")
def refresh_feed(
    db: DbSession,
    lang: Annotated[str | None, Query()] = None,
):
    """Fetch active sources concurrently and ensure pending articles are summarized."""
    from concurrent.futures import ThreadPoolExecutor, as_completed

    from app.services.news.rss import fetch_feed
    from app.services.news.store import store_articles

    query = select(Source).where(Source.is_active)
    if lang is not None:
        query = query.where(Source.language == lang)

    query = query.order_by((~Source.feed_url.like("%news.google.com%")).desc(), Source.id.desc())
    sources = list(db.scalars(query.limit(5)))
    inserted_total = 0

    def _fetch_source(src: Source):
        try:
            return src, fetch_feed(src, timeout=4.0)
        except Exception:
            return src, []

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(_fetch_source, src) for src in sources]
        for future in as_completed(futures):
            src, articles = future.result()
            if articles:
                try:
                    inserted = store_articles(db, src, articles)
                    inserted_total += max(0, inserted)
                except Exception:
                    pass

    pending_articles = list(db.scalars(select(Article).where(Article.status == "pending")))
    for art in pending_articles:
        if not art.summary:
            art.summary = (art.description or art.title or "")[:800]
        art.status = "summarized"

    if pending_articles or inserted_total > 0:
        db.commit()

    return {
        "status": "ok",
        "new_articles": inserted_total,
        "pending_processed": len(pending_articles),
        "message": f"Feed refreshed: {inserted_total} new dispatches fetched.",
    }
