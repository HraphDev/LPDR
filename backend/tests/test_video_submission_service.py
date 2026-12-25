"""Tests d'enregistrement et de mise en file des vidéos."""

from types import SimpleNamespace

from sqlalchemy.orm import Session

from backend.app.database.base import Base
from backend.app.database.session import create_database_engine
from backend.app.models import MediaFile, ProcessingJob, User
from backend.app.services.video_submission_service import (
    QueueUnavailableError,
    VideoSubmissionService,
)


class MemoryStorage:
    """Stockage objet simulé."""

    def __init__(self) -> None:
        self.objects: dict[str, bytes] = {}

    def upload_bytes(self, key: str, content: bytes, _content_type: str) -> str:
        self.objects[key] = content
        return "etag-test"

    def delete_object(self, key: str) -> None:
        self.objects.pop(key, None)


class FakeTask:
    """File qui retourne un identifiant Celery simulé."""

    def delay(self, job_id: int) -> SimpleNamespace:
        return SimpleNamespace(id=f"task-{job_id}")


def _create_user(session: Session) -> User:
    user = User(
        username="video-user",
        email="video@example.test",
        password_hash="test-hash",
        role="user",
    )
    session.add(user)
    session.commit()
    return user


def test_video_submission_persists_media_job_and_task_id() -> None:
    """La vidéo est stockée avant la file et le client reçoit un job suivi."""

    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    storage = MemoryStorage()
    with Session(engine) as session:
        user = _create_user(session)
        media, job = VideoSubmissionService(storage, FakeTask()).submit(
            session,
            user,
            "clip.avi",
            "video/x-msvideo",
            b"valid-video-bytes",
        )

        assert media.media_type == "video"
        assert media.object_key in storage.objects
        assert job.job_status == "pending"
        assert job.celery_task_id == f"task-{job.id}"
        assert session.get(ProcessingJob, job.id) is not None

    engine.dispose()


def test_queue_error_marks_job_failed_and_keeps_upload() -> None:
    """Une panne Redis laisse une trace explicite du média et du job."""

    class UnavailableTask:
        def delay(self, _job_id: int) -> None:
            raise ConnectionError("redis unavailable")

    engine = create_database_engine("sqlite://")
    Base.metadata.create_all(engine)
    storage = MemoryStorage()
    with Session(engine) as session:
        user = _create_user(session)
        try:
            VideoSubmissionService(storage, UnavailableTask()).submit(
                session,
                user,
                "clip.avi",
                "video/x-msvideo",
                b"valid-video-bytes",
            )
        except QueueUnavailableError:
            pass
        else:
            raise AssertionError("La panne Celery aurait dû être remontée.")

        job = session.query(ProcessingJob).one()
        media = session.get(MediaFile, job.media_id)
        assert job.job_status == "failed"
        assert media is not None and media.object_key in storage.objects

    engine.dispose()
