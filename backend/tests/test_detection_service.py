"""Tests d'orchestration image avec moteur et stockage simulés."""

from typing import Any

import numpy as np
import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.database.base import Base
from backend.app.database.session import create_database_engine
from backend.app.models import Detection, MediaFile, User
from backend.app.services.detection_service import DetectionService, response_status
from src.core.types import PlateResult, Status


class MemoryStorage:
    """Petit stockage objet en mémoire pour les tests."""

    def __init__(self) -> None:
        self.objects: dict[str, tuple[bytes, str]] = {}

    def upload_bytes(self, key: str, content: bytes, content_type: str) -> str:
        self.objects[key] = (content, content_type)
        return "etag-test"

    def delete_object(self, key: str) -> None:
        self.objects.pop(key, None)


class FakePipeline:
    """Retourne un résultat déterministe sans poids de modèle."""

    def __init__(self, results: list[PlateResult]) -> None:
        self.results = results

    def process_image_with_timing(
        self, _image: np.ndarray
    ) -> tuple[list[PlateResult], int]:
        return self.results, 12


def _make_user(session: Session) -> User:
    user = User(
        username="service-user",
        email="service-user@example.test",
        password_hash="not-used-in-service-test",
        role="user",
    )
    session.add(user)
    session.commit()
    return user


def test_process_image_persists_result_and_crop() -> None:
    """Le résultat, l'image originale et son crop sont associés au média."""

    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    storage = MemoryStorage()
    image = np.zeros((12, 20, 3), dtype=np.uint8)
    result = PlateResult((2, 3, 15, 10), "", 0.0, Status.NOT_RECOGNIZED)

    with Session(engine) as session:
        user = _make_user(session)
        media, results, elapsed = DetectionService(
            FakePipeline([result]), storage  # type: ignore[arg-type]
        ).process_image(
            session,
            user,
            "sample.jpg",
            "image/jpeg",
            b"image-data",
            image,
        )

        detection = session.scalar(select(Detection).where(Detection.media_id == media.id))
        assert media.processing_time_ms == 12
        assert elapsed == 12
        assert results == [result]
        assert detection is not None
        assert detection.status == Status.NOT_RECOGNIZED
        assert detection.crop_object_key in storage.objects
        assert response_status(results) == Status.NOT_RECOGNIZED
        assert len(storage.objects) == 2

    engine.dispose()


def test_no_plate_creates_media_without_invented_detection() -> None:
    """Une image sans plaque est persistée sans boîte fictive."""

    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    storage = MemoryStorage()
    image = np.zeros((8, 12, 3), dtype=np.uint8)

    with Session(engine) as session:
        user = _make_user(session)
        media, results, _ = DetectionService(
            FakePipeline([]), storage  # type: ignore[arg-type]
        ).process_image(session, user, "empty.jpg", "image/jpeg", b"image-data", image)

        assert results == []
        assert response_status(results) == Status.NO_PLATE_DETECTED
        assert session.scalar(select(func.count()).select_from(Detection)) == 0
        assert session.get(MediaFile, media.id) is not None
        assert len(storage.objects) == 1

    engine.dispose()


def test_database_failure_rolls_back_uploaded_objects() -> None:
    """Une erreur transactionnelle nettoie l'original et les crops téléversés."""

    class FailingRepository:
        @staticmethod
        def add_results(*_args: Any, **_kwargs: Any) -> None:
            raise RuntimeError("database failure")

    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    storage = MemoryStorage()
    image = np.zeros((12, 20, 3), dtype=np.uint8)
    result = PlateResult((2, 3, 15, 10), "", 0.0, Status.NOT_RECOGNIZED)

    with Session(engine) as session:
        user = _make_user(session)
        service = DetectionService(
            FakePipeline([result]),
            storage,  # type: ignore[arg-type]
            detection_repository=FailingRepository,  # type: ignore[arg-type]
        )
        with pytest.raises(RuntimeError, match="database failure"):
            service.process_image(session, user, "sample.jpg", "image/jpeg", b"bytes", image)

        assert session.scalar(select(func.count()).select_from(MediaFile)) == 0
        assert storage.objects == {}

    engine.dispose()
