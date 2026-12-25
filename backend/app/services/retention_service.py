"""Suppression des fichiers et lignes de base arrivés à expiration."""

import logging
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.models import MediaFile
from src.storage.file_manager import FileManager

LOGGER = logging.getLogger(__name__)


class RetentionService:
    """Supprime les médias expirés et leurs objets MinIO associés."""

    def cleanup(
        self,
        session: Session,
        file_manager: FileManager,
        retention_days: int,
        now: datetime | None = None,
    ) -> int:
        """Supprime les médias plus anciens que la durée configurée."""

        if retention_days <= 0:
            raise ValueError("La durée de conservation doit être positive.")
        current_time = now or datetime.now(UTC)
        cutoff = current_time - timedelta(days=retention_days)
        expired = list(
            session.scalars(
                select(MediaFile)
                .options(
                    selectinload(MediaFile.detections),
                    selectinload(MediaFile.processing_jobs),
                )
                .where(MediaFile.upload_date < cutoff)
            )
        )
        deleted = 0
        for media in expired:
            object_keys = [media.object_key]
            object_keys.extend(
                detection.crop_object_key
                for detection in media.detections
                if detection.crop_object_key is not None
            )
            try:
                for object_key in object_keys:
                    file_manager.delete_object(object_key)
            except Exception:
                LOGGER.exception("Suppression interrompue pour un média arrivé à expiration.")
                continue
            session.delete(media)
            deleted += 1
        session.commit()
        return deleted
