"""Tests de soumission vidéo et consultation asynchrone."""

from types import SimpleNamespace

import cv2
import numpy as np
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import hash_password
from backend.app.database.base import Base
from backend.app.database.session import create_database_engine, create_session_factory
from backend.app.main import create_app
from backend.app.models import User

JWT_TEST_KEY = "video-api-test-key-with-at-least-32-bytes"


class MemoryStorage:
    """Stockage objet simulé."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def upload_bytes(self, key: str, content: bytes, _content_type: str) -> str:
        self.objects[key] = content
        return "etag-test"

    def delete_object(self, key: str) -> None:
        self.objects.pop(key, None)


class FakeQueue:
    """Queue simulée qui conserve les identifiants jobs."""

    def __init__(self) -> None:
        self.job_ids: list[int] = []

    def delay(self, job_id: int) -> SimpleNamespace:
        self.job_ids.append(job_id)
        return SimpleNamespace(id=f"celery-{job_id}")


def _avi_bytes(tmp_path) -> bytes:
    path = tmp_path / "sample.avi"
    writer = cv2.VideoWriter(
        str(path), cv2.VideoWriter_fourcc(*"MJPG"), 5.0, (32, 24)
    )
    if not writer.isOpened():
        raise RuntimeError("Codec vidéo MJPG indisponible pour ce test.")
    writer.write(np.zeros((24, 32, 3), dtype=np.uint8))
    writer.release()
    return path.read_bytes()


def test_video_upload_is_queued_and_readable_by_job_id(monkeypatch, tmp_path) -> None:
    """L'upload donne un job pending puis GET renvoie son état de traitement."""

    monkeypatch.setenv("JWT_SECRET_KEY", JWT_TEST_KEY)
    get_settings.cache_clear()
    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    session_factory = create_session_factory(engine)
    with Session(engine) as session:
        session.add(
            User(
                username="video-client",
                email="video-client@example.test",
                password_hash=hash_password("video-password"),
                role="user",
            )
        )
        session.commit()
    queue = FakeQueue()
    storage = MemoryStorage()
    with TestClient(
        create_app(
            session_factory=session_factory,
            file_manager=storage,  # type: ignore[arg-type]
            video_task=queue,
        )
    ) as client:
        token_response = client.post(
            "/api/v1/auth/token",
            data={"username": "video-client", "password": "video-password"},
        )
        token = token_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        response = client.post(
            "/api/v1/detection/video",
            headers=headers,
            files={"upload": ("sample.avi", _avi_bytes(tmp_path), "video/x-msvideo")},
        )

        assert response.status_code == 202
        payload = response.json()
        assert payload["job_status"] == "pending"
        assert payload["detection_id"] > 0
        assert queue.job_ids == [payload["job_id"]]
        assert len(storage.objects) == 1

        result = client.get(
            f"/api/v1/detection/{payload['detection_id']}", headers=headers
        )
        assert result.status_code == 200
        assert result.json()["job_status"] == "pending"
        assert result.json()["detections"] == []

        history = client.get("/api/v1/history", headers=headers)
        assert history.status_code == 200
        assert history.json()["items"][0]["status"] is None
        assert history.json()["items"][0]["job_status"] == "pending"

    get_settings.cache_clear()
    engine.dispose()
