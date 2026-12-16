import sqlite3

from fastapi.testclient import TestClient

from mordeviel_api import community
from mordeviel_api.main import app
from .helpers import post_verified


def test_google_existing_account(tmp_path, monkeypatch):
    path = tmp_path / "google.sqlite3"
    monkeypatch.setenv("MORDEVIEL_COMMUNITY_DB", str(path))
    monkeypatch.setenv("MORDEVIEL_GOOGLE_WEB_CLIENT_ID", "")
    claims = dict(email="alice@example.test", email_verified=True, sub="123")
    monkeypatch.setattr(community, "verified_google_claims", lambda token, audience: claims)
    with TestClient(app) as api:
        def login(**fields):
            return api.post("/community/google", json={"id_token": "x" * 30, **fields})

        assert login().status_code == 503
        monkeypatch.setenv("MORDEVIEL_GOOGLE_WEB_CLIENT_ID", "test")
        assert login().json()["registration_required"]
        credentials = {"nickname": "Alice", "password": "test-password-123"}
        registered = post_verified(api, "/community/register", json=credentials)
        assert registered.status_code == 201
        claims["email_verified"] = False
        assert login().status_code == 401
        claims["email_verified"] = True
        assert login().json()["link_required"]
        assert login(password="incorrect").status_code == 401
        assert login(password=credentials["password"]).json()["token"]
        assert login().json()["user"]["nickname"] == "Alice"
        claims["sub"] = "456"
        assert login().status_code == 403
        claims["sub"] = "123"
        with sqlite3.connect(path) as db:
            assert db.execute("SELECT count(*) FROM users").fetchone()[0] == 1
            db.execute("UPDATE users SET banned=1")
        assert login().status_code == 403


def test_google_registration_and_password(tmp_path, monkeypatch):
    monkeypatch.setenv("MORDEVIEL_COMMUNITY_DB", str(tmp_path / "new.sqlite3"))
    monkeypatch.setenv("MORDEVIEL_GOOGLE_WEB_CLIENT_ID", "test")
    claims = dict(email="rubine@gmail.com", email_verified=True, sub="789")
    monkeypatch.setattr(community, "verified_google_claims", lambda token, audience: claims)
    with TestClient(app) as api:
        google = {"id_token": "x" * 30}
        credentials = {"nickname": "Rubine", "password": "test-password-123"}
        fields = google | credentials
        path = "/community/google/register"
        assert api.post(path, json=google).status_code == 422
        assert api.post(path, json=fields | {"nickname": "  "}).status_code == 422
        assert api.post(path, json=fields | {"password": "123"}).status_code == 422
        result = api.post(path, json=fields)
        assert result.status_code == 201
        assert result.json()["user"]["email_verified"]
        assert api.post(path, json=fields | {"nickname": "Autre"}).status_code == 409
        for route, body in [("google", google), ("login", credentials)]:
            login = api.post("/community/" + route, json=body).json()
            assert login["token"]
            assert login["user"] == result.json()["user"]
