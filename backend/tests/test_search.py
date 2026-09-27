from tests.test_feed import make_source, seed_article


def test_detail_returns_article(client, db, categories):
    source = make_source(db, categories, name="Feed")
    article = seed_article(db, source, "https://example.com/story")

    response = client.get(f"/api/articles/{article.id}")
    assert response.status_code == 200
    body = response.json()
    assert body["id"] == article.id
    assert body["title"] == "A headline"
    assert body["summary"] == "An AI summary of the story."
    assert body["keywords"] is None
    assert body["source"]["name"] == "Feed"
    assert body["category"]["slug"] == "world"


def test_detail_404_for_unknown_id(client):
    assert client.get("/api/articles/9999").status_code == 404


def test_search_matches_title_case_insensitively(client, db, categories):
    source = make_source(db, categories, name="Feed")
    seed_article(db, source, "https://example.com/a", title="Robot Dogs Deployed")
    seed_article(db, source, "https://example.com/b", title="Weather report")

    body = client.get("/api/articles", params={"q": "robot dogs"}).json()
    assert body["total"] == 1
    assert body["items"][0]["url"] == "https://example.com/a"


def test_search_matches_summary(client, db, categories):
    source = make_source(db, categories, name="Feed")
    seed_article(
        db,
        source,
        "https://example.com/a",
        title="Unrelated title",
        summary="Mentions volcanoes under the ice.",
    )
    seed_article(db, source, "https://example.com/b", title="Other news")

    body = client.get("/api/articles", params={"q": "volcanoes"}).json()
    assert body["total"] == 1
    assert body["items"][0]["url"] == "https://example.com/a"


def test_search_treats_percent_as_literal(client, db, categories):
    source = make_source(db, categories, name="Feed")
    seed_article(db, source, "https://example.com/a", title="Markets up 100% today")
    seed_article(db, source, "https://example.com/b", title="Markets up big")

    body = client.get("/api/articles", params={"q": "100%"}).json()
    assert body["total"] == 1
    assert body["items"][0]["url"] == "https://example.com/a"


def test_search_no_match_returns_empty(client, db, categories):
    source = make_source(db, categories, name="Feed")
    seed_article(db, source, "https://example.com/a")

    body = client.get("/api/articles", params={"q": "zzz-not-there"}).json()
    assert body["total"] == 0
    assert body["items"] == []


def test_search_combines_with_category_filter(client, db, categories):
    world = make_source(db, categories, name="WorldFeed", category_index=0)
    tech = make_source(db, categories, name="TechFeed", category_index=1)
    seed_article(db, world, "https://example.com/w", title="Quantum policy debate")
    seed_article(db, tech, "https://example.com/t", title="Quantum chip unveiled")

    body = client.get(
        "/api/articles",
        params={"q": "quantum", "category_id": categories[1].id},
    ).json()
    assert body["total"] == 1
    assert body["items"][0]["url"] == "https://example.com/t"


def test_articles_status_filter(client, db, categories):
    source = make_source(db, categories, name="Feed")
    seed_article(db, source, "https://example.com/s1")
    seed_article(db, source, "https://example.com/p1", status="pending")

    summarized = client.get("/api/articles", params={"status": "summarized"}).json()
    assert summarized["total"] == 1
    assert summarized["items"][0]["url"] == "https://example.com/s1"

    pending = client.get("/api/articles", params={"status": "pending"}).json()
    assert pending["total"] == 1
    assert pending["items"][0]["url"] == "https://example.com/p1"

    everything = client.get("/api/articles").json()
    assert everything["total"] == 2

    assert client.get("/api/articles", params={"status": "bogus"}).status_code == 422
