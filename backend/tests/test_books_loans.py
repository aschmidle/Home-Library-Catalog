from unittest.mock import patch


def _login(client, pid, pin):
    r = client.post("/api/auth/login", json={"patron_id": pid, "pin": pin})
    assert r.status_code == 200, r.text


def test_admin_can_create_book_with_manual_metadata(client, admin_user):
    _login(client, "ADMIN", "1234")
    r = client.post(
        "/api/books",
        json={
            "title": "Manual Book",
            "authors": ["Jane Doe"],
            "genre": "fiction",
        },
    )
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["call_number"] == "FIC DOE"
    assert body["available"] is True


def test_create_book_via_isbn_uses_openlibrary(client, admin_user):
    _login(client, "ADMIN", "1234")
    fake = {
        "found": True,
        "partial": False,
        "isbn": "9781593279288",
        "title": "Python Crash Course",
        "authors": ["Eric Matthes"],
        "genre": "nonfiction",
        "dewey_class": "005.133",
        "raw": {"x": 1},
        "missing": [],
    }
    with patch("app.routers.books.lookup_isbn", return_value=fake):
        r = client.post("/api/books", json={"isbn": "9781593279288"})
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["title"] == "Python Crash Course"
    assert body["call_number"] == "005.133 MAT"
    assert body["raw_metadata"] == {"x": 1}


def test_patron_cannot_create_book(client, admin_user, patron_user):
    _login(client, "P0001", "4242")
    r = client.post("/api/books", json={"title": "x", "authors": ["y"], "genre": "fiction"})
    assert r.status_code == 403


def test_search_filters_by_query(client, admin_user, patron_user):
    _login(client, "ADMIN", "1234")
    client.post("/api/books", json={"title": "Cooking 101", "authors": ["Sam Chef"], "genre": "nonfiction", "dewey_class": "641"})
    client.post("/api/books", json={"title": "Mystery Manor", "authors": ["Agatha Sleuth"], "genre": "fiction"})
    client.post("/api/auth/logout")

    _login(client, "P0001", "4242")
    r = client.get("/api/books?q=cooking")
    assert r.status_code == 200
    titles = [b["title"] for b in r.json()]
    assert titles == ["Cooking 101"]

    r = client.get("/api/books?q=sleuth")
    assert [b["title"] for b in r.json()] == ["Mystery Manor"]


def test_checkout_flow_30_day_due(client, admin_user, patron_user):
    _login(client, "ADMIN", "1234")
    r = client.post("/api/books", json={"title": "Book A", "authors": ["A B"], "genre": "fiction"})
    book_id = r.json()["id"]
    client.post("/api/auth/logout")

    _login(client, "P0001", "4242")
    r = client.post(f"/api/loans/checkout/{book_id}")
    assert r.status_code == 201, r.text
    body = r.json()
    from datetime import datetime
    delta = datetime.fromisoformat(body["due_at"]) - datetime.fromisoformat(body["checked_out_at"])
    assert 29 <= delta.days <= 30
    assert body["overdue"] is False

    r = client.post(f"/api/loans/checkout/{book_id}")
    assert r.status_code == 409  # already checked out

    r = client.get("/api/loans/me")
    assert len(r.json()) == 1

    r = client.post(f"/api/loans/return/{book_id}")
    assert r.status_code == 200
    assert r.json()["returned_at"] is not None

    r = client.get("/api/loans/me")
    assert r.json() == []


def test_admin_cannot_checkout(client, admin_user):
    _login(client, "ADMIN", "1234")
    r = client.post("/api/books", json={"title": "Book A", "authors": ["A B"], "genre": "fiction"})
    book_id = r.json()["id"]
    r = client.post(f"/api/loans/checkout/{book_id}")
    assert r.status_code == 403


def test_create_patron_returns_id(client, admin_user):
    _login(client, "ADMIN", "1234")
    r = client.post("/api/patrons", json={"name": "Bob", "pin": "5555"})
    assert r.status_code == 201
    assert r.json()["id"] == "P0001"
    r = client.post("/api/patrons", json={"name": "Carol", "pin": "6666"})
    assert r.json()["id"] == "P0002"


def test_book_create_requires_title_and_authors(client, admin_user):
    _login(client, "ADMIN", "1234")
    r = client.post("/api/books", json={"genre": "fiction"})
    assert r.status_code == 422
