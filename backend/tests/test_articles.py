from app.models import Source
from app.services.news.store import store_articles
from tests.test_store import make_article


def test_articles_endpoint_empty(client):
    response = client.get("/api/articles")
    assert response.status_code == 200
    body = response.json()
    assert body == {"items": [], "total": 0, "page": 1, "page_size": 20}


def test_articles_endpoint_returns_stored(client, db, categories):
    source = Source(
        name="Feed",
        type="rss",
        feed_url="https://example.com/rss",
        default_category_id=categories[0].id,
    )
    db.add(source)
    db.commit()
    store_articles(db, source, [make_article()])

    response = client.get("/api/articles")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    item = body["items"][0]
    assert item["title"] == "A headline"
    assert item["status"] == "pending"
    assert item["category_id"] == categories[0].id


def test_articles_endpoint_filters_by_category(client, db, categories):
    source = Source(
        name="Feed",
        type="rss",
        feed_url="https://example.com/rss",
        default_category_id=categories[0].id,
    )
    db.add(source)
    db.commit()
    store_articles(db, source, [make_article()])

    assert (
        client.get("/api/articles", params={"category_id": categories[0].id}).json()["total"] == 1
    )
    assert (
        client.get("/api/articles", params={"category_id": categories[1].id}).json()["total"] == 0
    )


def test_articles_endpoint_validates_pagination(client):
    assert client.get("/api/articles", params={"page": 0}).status_code == 422
    assert client.get("/api/articles", params={"page_size": 51}).status_code == 422
