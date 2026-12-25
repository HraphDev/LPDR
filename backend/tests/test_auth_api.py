"""Tests d'authentification HTTP avec une base SQLite."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import hash_password, verify_password
from backend.app.database.base import Base
from backend.app.database.session import create_database_engine, create_session_factory
from backend.app.main import create_app
from backend.app.models import User


def test_auth_routes_issue_and_validate_bearer_token(monkeypatch) -> None:
    """La connexion délivre un jeton, le profil exige ce jeton."""

    monkeypatch.setenv("JWT_SECRET_KEY", "auth-api-test-key-with-at-least-32-bytes")
    get_settings.cache_clear()
    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    session_factory = create_session_factory(engine)
    with Session(engine) as session:
        session.add(
            User(
                username="api-user",
                email="api-user@example.test",
                password_hash=hash_password("correct-password"),
                role="user",
            )
        )
        session.add(
            User(
                username="api-admin",
                email="api-admin@example.test",
                password_hash=hash_password("admin-password"),
                role="admin",
            )
        )
        session.commit()

    with TestClient(create_app(session_factory=session_factory)) as client:
        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.json() == {
            "status": "ok",
            "pipeline": "unavailable",
            "storage": "unavailable",
            "video_queue": "unavailable",
        }

        anonymous = client.get("/api/v1/auth/me")
        assert anonymous.status_code == 401

        bad_login = client.post(
            "/api/v1/auth/token",
            data={"username": "api-user", "password": "wrong-password"},
        )
        assert bad_login.status_code == 401

        login = client.post(
            "/api/v1/auth/token",
            data={"username": "api-user", "password": "correct-password"},
        )
        assert login.status_code == 200
        response = login.json()
        assert response["token_type"] == "bearer"
        assert response["expires_in"] > 0

        profile = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {response['access_token']}"},
        )
        assert profile.status_code == 200
        assert profile.json() == {
            "id": 1,
            "username": "api-user",
            "email": "api-user@example.test",
            "role": "user",
        }

        forbidden = client.post(
            "/api/v1/auth/users",
            headers={"Authorization": f"Bearer {response['access_token']}"},
            json={
                "username": "new-user",
                "email": "new-user@example.test",
                "password": "a-long-enough-password",
                "role": "user",
            },
        )
        assert forbidden.status_code == 403

        admin_login = client.post(
            "/api/v1/auth/token",
            data={"username": "api-admin", "password": "admin-password"},
        )
        admin_token = admin_login.json()["access_token"]
        short_password = client.post(
            "/api/v1/auth/users",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "username": "short-user",
                "email": "short@example.com",
                "password": "too-short",
                "role": "user",
            },
        )
        assert short_password.status_code == 422

        created = client.post(
            "/api/v1/auth/users",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "username": "new-user",
                "email": "new-user@example.com",
                "password": "a-long-enough-password",
                "role": "user",
            },
        )
        assert created.status_code == 201
        assert created.json()["role"] == "user"
        with Session(engine) as session:
            stored = session.query(User).filter_by(username="new-user").one()
            assert verify_password("a-long-enough-password", stored.password_hash)
            assert stored.password_hash != "a-long-enough-password"

    get_settings.cache_clear()
    engine.dispose()
