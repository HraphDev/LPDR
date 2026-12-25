"""Requêtes persistantes pour les jobs Celery."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import ProcessingJob


class ProcessingJobRepository:
    """Encapsule les créations et lectures de jobs vidéo."""

    @staticmethod
    def add(session: Session, media_id: int) -> ProcessingJob:
        """Ajoute un job en attente dans la transaction courante."""

        job = ProcessingJob(media_id=media_id, job_status="pending")
        session.add(job)
        session.flush()
        return job

    @staticmethod
    def get_by_id(session: Session, job_id: int) -> ProcessingJob | None:
        """Charge un job par son identifiant."""

        return session.get(ProcessingJob, job_id)

    @staticmethod
    def get_for_media(session: Session, media_id: int) -> ProcessingJob | None:
        """Retourne le job rattaché à un média vidéo."""

        return session.scalar(
            select(ProcessingJob)
            .where(ProcessingJob.media_id == media_id)
            .order_by(ProcessingJob.id.desc())
        )
