import pytest
from sqlalchemy import select

from app.models import Article, Source
from app.services.news.store import store_articles
from app.services.news.urls import url_hash

EMAIL = "reader@example.com"
PASSWORD = "supersecret1"


def make_source(db, categories, name="Feed", category_index=0):
    source = Source(
        name=name,
        type="rss",
        feed_url=f"https://example.com/{name}",
        default_category_id=categories[category_index].id,
    )
    db.add(source)
    db.commit()
    return source


def seed_article(
    db,
    source,
    url,
    status="summarized",
    summary="An AI summary of the story.",
    title="A headline",
):
    store_articles(
        db,
        source,
        [
            {
                "title": title,
                "url": url,
                "url_hash": url_hash(url),
                "description": "The teaser sentence.",
                "image_url": None,
                "published_at": None,
            }
        ],
    )
    article = db.scalar(select(Article).where(Article.url == url))
    article.status = status
    article.summary = summary
    db.commit()
    return article


@pytest.fixture()
def auth(client, categories):
    client.post(
        "/api/auth/register",
        json={"email": EMAIL, "password": PASSWORD, "category_ids": [categories[0].id]},
    )
    response = client.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_feed_requires_auth(client):
    assert client.get("/api/feed").status_code == 401


def test_feed_returns_only_preferred_categories_and_summarized(client, db, categories, auth):
    world_source = make_source(db, categories, name="WorldFeed", category_index=0)
    tech_source = make_source(db, categories, name="TechFeed", category_index=1)
    seed_article(db, world_source, "https://example.com/world-sum")
    seed_article(db, world_source, "https://example.com/world-pending", status="pending")
    seed_article(db, tech_source, "https://example.com/tech-sum")

    response = client.get("/api/feed", headers=auth)
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["url"] == "https://example.com/world-sum"
    assert body["items"][0]["status"] == "summarized"


def test_feed_empty_preferences_returns_empty(client, db, categories):
    client.post(
        "/api/auth/register",
        json={"email": EMAIL, "password": PASSWORD, "category_ids": []},
    )
    response = client.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    headers = {"Authorization": f"Bearer {response.json()['access_token']}"}

    body = client.get("/api/feed", headers=headers).json()
    assert body["total"] == 0
    assert body["items"] == []


def test_feed_pagination(client, db, categories, auth):
    source = make_source(db, categories, name="WorldFeed")
    for index in range(3):
        seed_article(db, source, f"https://example.com/story-{index}")

    page_one = client.get("/api/feed", headers=auth, params={"page_size": 2}).json()
    page_two = client.get("/api/feed", headers=auth, params={"page_size": 2, "page": 2}).json()
    assert page_one["total"] == 3
    assert len(page_one["items"]) == 2
    assert len(page_two["items"]) == 1


def test_feed_search_within_preferences(client, db, categories, auth):
    source = make_source(db, categories, name="WorldFeed")
    tech_source = make_source(db, categories, name="TechFeed", category_index=1)
    seed_article(
        db,
        source,
        "https://example.com/match",
        title="Quantum computing leaps ahead",
    )
    seed_article(db, source, "https://example.com/other", title="Nothing to see")
    seed_article(db, tech_source, "https://example.com/tech", title="Quantum computing in chips")

    body = client.get("/api/feed", headers=auth, params={"q": "quantum"}).json()
    assert body["total"] == 1
    assert body["items"][0]["url"] == "https://example.com/match"
