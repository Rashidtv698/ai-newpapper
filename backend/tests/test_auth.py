EMAIL = "reader@example.com"
PASSWORD = "supersecret1"


def register_payload(category_ids=None):
    return {
        "email": EMAIL,
        "password": PASSWORD,
        "category_ids": category_ids or [],
    }


def auth_headers(client):
    response = client.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_register_and_login(client, categories):
    response = client.post("/api/auth/register", json=register_payload([categories[0].id]))
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == EMAIL
    assert [c["slug"] for c in body["categories"]] == ["world"]

    response = client.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_register_duplicate_email(client, categories):
    assert client.post("/api/auth/register", json=register_payload()).status_code == 201
    response = client.post("/api/auth/register", json=register_payload())
    assert response.status_code == 409


def test_register_invalid_category(client, categories):
    response = client.post("/api/auth/register", json=register_payload([999]))
    assert response.status_code == 404


def test_register_short_password(client, categories):
    payload = register_payload()
    payload["password"] = "short"
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 422


def test_login_wrong_password(client, categories):
    client.post("/api/auth/register", json=register_payload())
    response = client.post("/api/auth/login", json={"email": EMAIL, "password": "wrong-pass"})
    assert response.status_code == 401


def test_me_requires_auth(client, categories):
    response = client.get("/api/me")
    assert response.status_code == 401


def test_me_and_update_preferences(client, categories):
    client.post("/api/auth/register", json=register_payload([categories[0].id]))

    response = client.get("/api/me", headers=auth_headers(client))
    assert response.status_code == 200
    assert response.json()["email"] == EMAIL

    response = client.put(
        "/api/me/preferences",
        json={"category_ids": [categories[1].id, categories[2].id]},
        headers=auth_headers(client),
    )
    assert response.status_code == 200
    slugs = sorted(c["slug"] for c in response.json()["categories"])
    assert slugs == ["sports", "technology"]


def test_list_categories(client, categories):
    response = client.get("/api/categories")
    assert response.status_code == 200
    assert [c["slug"] for c in response.json()] == ["world", "technology", "sports"]
