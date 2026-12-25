"""Tests de suppression avec date contrôlée et stockage objet simulé."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.database.base import Base
from backend.app.database.session import create_database_engine
from backend.app.models import Detection, MediaFile, User
from backend.app.services.retention_service import RetentionService


class MemoryStorage:
    """Stockage objet simulé qui garde les suppressions observables."""

    def __init__(self) -> None:
        self.deleted: list[str] = []

    def delete_object(self, key: str) -> None:
        self.deleted.append(key)


def test_retention_deletes_expired_media_and_its_crop() -> None:
    """L'original, le crop et les métadonnées expirées sont supprimés ensemble."""

    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    now = datetime.now(UTC)
    storage = MemoryStorage()
    with Session(engine) as session:
        user = User(
            username="retention-user",
            email="retention@example.test",
            password_hash="test-hash",
            role="user",
        )
        expired = MediaFile(
            owner=user,
            filename="expired.jpg",
            object_key="media/old/original.jpg",
            media_type="image",
            content_type="image/jpeg",
            size_bytes=12,
            upload_date=now - timedelta(days=31),
        )
        current = MediaFile(
            owner=user,
            filename="current.jpg",
            object_key="media/new/original.jpg",
            media_type="image",
            content_type="image/jpeg",
            size_bytes=12,
            upload_date=now - timedelta(days=2),
        )
        expired.detections.append(
            Detection(
                plate_text="ABC",
                confidence=0.8,
                crop_object_key="media/old/crops/plate.jpg",
                bbox={"x1": 1, "y1": 1, "x2": 4, "y2": 3},
                status="completed",
            )
        )
        session.add_all([expired, current])
        session.commit()

        deleted = RetentionService().cleanup(session, storage, retention_days=30, now=now)

        remaining = list(session.scalars(select(MediaFile)))
        assert deleted == 1
        assert [media.filename for media in remaining] == ["current.jpg"]
        assert set(storage.deleted) == {
            "media/old/original.jpg",
            "media/old/crops/plate.jpg",
        }

    engine.dispose()
