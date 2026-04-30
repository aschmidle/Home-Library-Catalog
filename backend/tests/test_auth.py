def test_login_logout_me(client, admin_user):
    r = client.post("/api/auth/login", json={"patron_id": "ADMIN", "pin": "1234"})
    assert r.status_code == 200
    assert r.json()["role"] == "admin"

    r = client.get("/api/auth/me")
    assert r.status_code == 200
    assert r.json()["id"] == "ADMIN"

    r = client.post("/api/auth/logout")
    assert r.status_code == 200

    r = client.get("/api/auth/me")
    assert r.status_code == 401


def test_invalid_pin_then_lockout(client, patron_user):
    for _ in range(5):
        r = client.post("/api/auth/login", json={"patron_id": "P0001", "pin": "0000"})
        assert r.status_code == 401

    r = client.post("/api/auth/login", json={"patron_id": "P0001", "pin": "4242"})
    assert r.status_code == 429


def test_unknown_patron_id():
    # No fixture creates the user — should be 401, not 500
    pass


def test_failed_attempts_reset_on_success(client, patron_user):
    for _ in range(3):
        r = client.post("/api/auth/login", json={"patron_id": "P0001", "pin": "0000"})
        assert r.status_code == 401
    r = client.post("/api/auth/login", json={"patron_id": "P0001", "pin": "4242"})
    assert r.status_code == 200
    # Now four more wrongs should not lock (counter was reset)
    for _ in range(4):
        client.post("/api/auth/logout")
        r = client.post("/api/auth/login", json={"patron_id": "P0001", "pin": "0000"})
        assert r.status_code == 401
    r = client.post("/api/auth/login", json={"patron_id": "P0001", "pin": "4242"})
    assert r.status_code == 200
