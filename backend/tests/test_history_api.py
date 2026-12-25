"""Tests des endpoints historique, recherche et analytics par rôle."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import hash_password
from backend.app.database.base import Base
from backend.app.database.session import create_database_engine, create_session_factory
from backend.app.main import create_app
from backend.app.models import Detection, MediaFile, User

JWT_TEST_KEY = "history-api-test-key-with-at-least-32-bytes"


def test_history_search_and_analytics_are_scoped_by_role(monkeypatch) -> None:
    """Les utilisateurs ne lisent que leurs médias; l'admin voit l'ensemble."""

    monkeypatch.setenv("JWT_SECRET_KEY", JWT_TEST_KEY)
    get_settings.cache_clear()
    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    session_factory = create_session_factory(engine)
    with Session(engine) as session:
        owner = User(
            username="owner",
            email="owner@example.test",
            password_hash=hash_password("owner-password"),
            role="user",
        )
        other = User(
            username="other",
            email="other@example.test",
            password_hash=hash_password("other-password"),
            role="user",
        )
        admin = User(
            username="admin",
            email="admin@example.test",
            password_hash=hash_password("admin-password"),
            role="admin",
        )
        session.add_all([owner, other, admin])
        session.flush()
        owner_media = MediaFile(
            user_id=owner.id,
            filename="owner.jpg",
            object_key="media/owner/original.jpg",
            media_type="image",
            content_type="image/jpeg",
            size_bytes=32,
        )
        no_plate_media = MediaFile(
            user_id=owner.id,
            filename="no-plate.jpg",
            object_key="media/owner/no-plate.jpg",
            media_type="image",
            content_type="image/jpeg",
            size_bytes=32,
        )
        other_media = MediaFile(
            user_id=other.id,
            filename="other.jpg",
            object_key="media/other/original.jpg",
            media_type="image",
            content_type="image/jpeg",
            size_bytes=32,
        )
        session.add_all([owner_media, no_plate_media, other_media])
        session.flush()
        session.add_all(
            [
                Detection(
                    media_id=owner_media.id,
                    plate_text="AB123",
                    confidence=0.91,
                    bbox={"x1": 1, "y1": 2, "x2": 5, "y2": 4},
                    status="completed",
                ),
                Detection(
                    media_id=owner_media.id,
                    plate_text="",
                    confidence=0.32,
                    bbox={"x1": 6, "y1": 2, "x2": 10, "y2": 4},
                    status="low_confidence",
                ),
                Detection(
                    media_id=other_media.id,
                    plate_text="AB999",
                    confidence=0.95,
                    bbox={"x1": 1, "y1": 2, "x2": 5, "y2": 4},
                    status="completed",
                ),
            ]
        )
        session.commit()

    with TestClient(create_app(session_factory=session_factory)) as client:
        owner_token = client.post(
            "/api/v1/auth/token",
            data={"username": "owner", "password": "owner-password"},
        ).json()["access_token"]
        owner_headers = {"Authorization": f"Bearer {owner_token}"}

        history = client.get("/api/v1/history", headers=owner_headers)
        assert history.status_code == 200
        assert history.json()["total"] == 2
        assert {item["filename"] for item in history.json()["items"]} == {
            "owner.jpg",
            "no-plate.jpg",
        }

        search = client.get(
            "/api/v1/history/search",
            params={"query": "AB"},
            headers=owner_headers,
        )
        assert search.status_code == 200
        assert search.json()["total"] == 1
        assert search.json()["items"][0]["plate_text"] == "AB123"

        user_analytics = client.get("/api/v1/analytics/overview", headers=owner_headers)
        assert user_analytics.status_code == 200
        assert user_analytics.json() == {
            "total_uploads": 2,
            "total_detections": 2,
            "completed_recognitions": 1,
            "recognition_rate": 0.5,
            "status_counts": {
                "completed": 1,
                "low_confidence": 1,
                "not_recognized": 0,
                "no_plate_detected": 1,
            },
        }

        admin_token = client.post(
            "/api/v1/auth/token",
            data={"username": "admin", "password": "admin-password"},
        ).json()["access_token"]
        admin_analytics = client.get(
            "/api/v1/analytics/overview",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert admin_analytics.status_code == 200
        assert admin_analytics.json()["total_uploads"] == 3
        assert admin_analytics.json()["total_detections"] == 3

    get_settings.cache_clear()
    engine.dispose()
