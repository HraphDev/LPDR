"""Requêtes persistantes pour les médias et leurs propriétaires."""

from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.models import MediaFile


class MediaRepository:
    """Encapsule les lectures et écritures de métadonnées média."""

    @staticmethod
    def add(
        session: Session,
        *,
        user_id: int,
        filename: str,
        object_key: str,
        media_type: str,
        content_type: str,
        size_bytes: int,
        processing_time_ms: int | None = None,
    ) -> MediaFile:
        """Ajoute un média sans valider la transaction appelante."""

        media = MediaFile(
            user_id=user_id,
            filename=filename,
            object_key=object_key,
            media_type=media_type,
            content_type=content_type,
            size_bytes=size_bytes,
            processing_time_ms=processing_time_ms,
        )
        session.add(media)
        session.flush()
        return media

    @staticmethod
    def get_for_user(
        session: Session,
        media_id: int,
        user_id: int | None = None,
    ) -> MediaFile | None:
        """Charge un média et ses détections, en limitant l'accès au propriétaire."""

        statement = (
            select(MediaFile)
            .options(
                selectinload(MediaFile.detections),
                selectinload(MediaFile.processing_jobs),
            )
            .where(MediaFile.id == media_id)
        )
        if user_id is not None:
            statement = statement.where(MediaFile.user_id == user_id)
        return session.scalar(statement)


class DetectionRepository:
    """Ajoute et recherche les résultats associés à un média."""

    @staticmethod
    def add_results(
        session: Session,
        media_id: int,
        results: list[dict[str, Any]],
    ) -> None:
        """Ajoute les résultats de plaques dans la transaction courante."""

        from backend.app.models import Detection

        session.add_all(Detection(media_id=media_id, **result) for result in results)
