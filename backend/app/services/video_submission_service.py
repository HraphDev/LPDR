"""Stockage d'une vidéo et soumission de son job Celery."""

import logging
import mimetypes
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from sqlalchemy.orm import Session

from backend.app.models import MediaFile, ProcessingJob, User
from backend.app.repositories.job_repository import ProcessingJobRepository
from backend.app.repositories.media_repository import MediaRepository
from src.storage.file_manager import FileManager

LOGGER = logging.getLogger(__name__)


class QueueUnavailableError(RuntimeError):
    """Indique que Celery n'a pas accepté le job vidéo."""


class VideoSubmissionService:
    """Persiste un upload vidéo avant de le confier à Celery."""

    def __init__(
        self,
        file_manager: FileManager,
        video_task: Any,
        media_repository: type[MediaRepository] = MediaRepository,
        job_repository: type[ProcessingJobRepository] = ProcessingJobRepository,
    ) -> None:
        self._files = file_manager
        self._task = video_task
        self._media = media_repository
        self._jobs = job_repository

    def submit(
        self,
        session: Session,
        user: User,
        filename: str,
        content_type: str,
        content: bytes,
    ) -> tuple[MediaFile, ProcessingJob]:
        """Téléverse la vidéo, crée le job puis enregistre son identifiant Celery."""

        media_key = uuid4().hex
        extension = mimetypes.guess_extension(content_type) or ".bin"
        object_key = f"media/{media_key}/original{extension}"
        self._files.upload_bytes(object_key, content, content_type)
        try:
            media = self._media.add(
                session,
                user_id=user.id,
                filename=filename,
                object_key=object_key,
                media_type="video",
                content_type=content_type,
                size_bytes=len(content),
            )
            job = self._jobs.add(session, media.id)
            session.commit()
        except Exception:
            session.rollback()
            self._files.delete_object(object_key)
            raise

        try:
            async_result = self._task.delay(job.id)
        except Exception as exc:
            job.job_status = "failed"
            job.error_message = "La file Celery n'a pas accepté le traitement."
            job.completed_at = datetime.now(UTC)
            session.commit()
            LOGGER.exception("Échec de soumission d'un job vidéo.")
            raise QueueUnavailableError("La file de traitement vidéo est indisponible.") from exc

        job.celery_task_id = async_result.id
        session.commit()
        return media, job
