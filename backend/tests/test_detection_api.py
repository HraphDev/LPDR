"""Tests HTTP d'analyse image et de consultation des résultats."""

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.core.security import hash_password
from backend.app.database.base import Base
from backend.app.database.session import create_database_engine, create_session_factory
from backend.app.main import create_app
from backend.app.models import User
from src.core.types import PlateResult, Status

JWT_TEST_KEY = "detection-api-test-key-with-at-least-32-bytes"


class MemoryStorage:
    """Stockage objet simulé pour les routes image."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def upload_bytes(self, key: str, content: bytes, _content_type: str) -> str:
        self.objects[key] = content
        return "etag-test"

    def delete_object(self, key: str) -> None:
        self.objects.pop(key, None)

    def download_bytes(self, key: str) -> bytes:
        return self.objects[key]


class FakePipeline:
    """Pipeline simulé avec des résultats contrôlés par chaque test."""

    def __init__(self, results: list[PlateResult]) -> None:
        self.results = results

    def process_image_with_timing(
        self, _image: np.ndarray
    ) -> tuple[list[PlateResult], int]:
        return self.results, 7


def make_client(monkeypatch, results: list[PlateResult]) -> tuple[TestClient, object, object]:
    """Construit une API test avec SQLite et un utilisateur connu."""

    monkeypatch.setenv("JWT_SECRET_KEY", JWT_TEST_KEY)
    get_settings.cache_clear()
    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    session_factory = create_session_factory(engine)
    with Session(engine) as session:
        session.add(
            User(
                username="image-user",
                email="image-user@example.test",
                password_hash=hash_password("test-password"),
                role="user",
            )
        )
        session.commit()
    storage = MemoryStorage()
    app = create_app(
        pipeline=FakePipeline(results),
        session_factory=session_factory,
        file_manager=storage,  # type: ignore[arg-type]
    )
    return TestClient(app), engine, storage


def _login(client: TestClient) -> str:
    response = client.post(
        "/api/v1/auth/token",
        data={"username": "image-user", "password": "test-password"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def _png_bytes() -> bytes:
    success, encoded = cv2.imencode(".png", np.zeros((12, 20, 3), dtype=np.uint8))
    assert success
    return encoded.tobytes()


def test_image_route_persists_and_returns_single_plate(monkeypatch) -> None:
    """Une analyse valide renvoie le contrat documenté et se relit par identifiant."""

    client, engine, storage = make_client(
        monkeypatch,
        [PlateResult((2, 3, 15, 10), "ABC", 0.94, Status.COMPLETED)],
    )
    with client:
        token = _login(client)
        headers = {"Authorization": f"Bearer {token}"}
        response = client.post(
            "/api/v1/detection/image",
            headers=headers,
            files={"upload": ("plate.png", _png_bytes(), "image/png")},
        )

        assert response.status_code == 200
        payload = response.json()
        assert payload["status"] == Status.COMPLETED
        assert payload["detected"] is True
        assert payload["plate"] == {
            "text": "ABC",
            "confidence": 0.94,
            "bounding_box": [2, 3, 15, 10],
            "status": Status.COMPLETED,
            "province": None,
        }
        assert payload["processing_time_ms"] == 7
        assert len(storage.objects) == 2

        retrieved = client.get(
            f"/api/v1/detection/{payload['detection_id']}", headers=headers
        )
        assert retrieved.status_code == 200
        assert retrieved.json()["plate"] == payload["plate"]

    get_settings.cache_clear()
    engine.dispose()


@pytest.mark.parametrize(
    ("results", "expected_status", "detected"),
    [
        ([], Status.NO_PLATE_DETECTED, False),
        (
            [PlateResult((2, 3, 15, 10), "", 0.31, Status.LOW_CONFIDENCE)],
            Status.LOW_CONFIDENCE,
            True,
        ),
    ],
)
def test_image_route_preserves_no_plate_and_low_confidence_statuses(
    monkeypatch,
    results: list[PlateResult],
    expected_status: str,
    detected: bool,
) -> None:
    """Une absence de boîte et une faible confiance restent distinctes."""

    client, engine, _storage = make_client(monkeypatch, results)
    with client:
        token = _login(client)
        response = client.post(
            "/api/v1/detection/image",
            headers={"Authorization": f"Bearer {token}"},
            files={"upload": ("plate.png", _png_bytes(), "image/png")},
        )

        assert response.status_code == 200
        assert response.json()["status"] == expected_status
        assert response.json()["detected"] is detected
        if detected:
            assert response.json()["plate"] is not None
        else:
            assert response.json()["plate"] is None

    get_settings.cache_clear()
    engine.dispose()


def test_image_route_rejects_video_mime_and_corrupt_image(monkeypatch) -> None:
    """Le type MIME et le décodage réel sont tous deux contrôlés."""

    client, engine, _storage = make_client(monkeypatch, [])
    with client:
        token = _login(client)
        headers = {"Authorization": f"Bearer {token}"}
        wrong_type = client.post(
            "/api/v1/detection/image",
            headers=headers,
            files={"upload": ("video.mp4", b"video", "video/mp4")},
        )
        corrupt = client.post(
            "/api/v1/detection/image",
            headers=headers,
            files={"upload": ("corrupt.png", b"not-an-image", "image/png")},
        )

        assert wrong_type.status_code == 415
        assert corrupt.status_code == 400

    get_settings.cache_clear()
    engine.dispose()


def test_original_and_crop_routes_are_owner_only(monkeypatch) -> None:
    """Le propriétaire relit l'image et le crop; un autre compte reçoit 404."""

    client, engine, storage = make_client(
        monkeypatch,
        [PlateResult((2, 3, 15, 10), "ABC", 0.94, Status.COMPLETED)],
    )
    with Session(engine) as session:
        session.add(
            User(
                username="other-user",
                email="other-user@example.test",
                password_hash=hash_password("other-password"),
                role="user",
            )
        )
        session.commit()
    with client:
        headers = {"Authorization": f"Bearer {_login(client)}"}
        image = _png_bytes()
        media_id = client.post(
            "/api/v1/detection/image",
            headers=headers,
            files={"upload": ("plate.png", image, "image/png")},
        ).json()["detection_id"]
        plate_id = client.get("/api/v1/history", headers=headers).json()["items"][0][
            "detections"
        ][0]["id"]

        original = client.get(f"/api/v1/detection/{media_id}/original", headers=headers)
        assert original.status_code == 200
        assert original.content == image
        assert original.headers["content-type"] == "image/png"

        crop = client.get(f"/api/v1/detection/{media_id}/crops/{plate_id}", headers=headers)
        assert crop.status_code == 200
        assert crop.headers["content-type"] == "image/jpeg"
        assert crop.content[:2] == b"\xff\xd8"

        missing = client.get(f"/api/v1/detection/{media_id}/crops/999", headers=headers)
        assert missing.status_code == 404
        assert client.get(f"/api/v1/detection/{media_id}/original").status_code == 401

        other_token = client.post(
            "/api/v1/auth/token",
            data={"username": "other-user", "password": "other-password"},
        ).json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}
        assert (
            client.get(f"/api/v1/detection/{media_id}/original", headers=other_headers).status_code
            == 404
        )

        storage.objects.clear()
        gone = client.get(f"/api/v1/detection/{media_id}/original", headers=headers)
        assert gone.status_code == 404

    get_settings.cache_clear()
    engine.dispose()
