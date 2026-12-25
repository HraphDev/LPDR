"""Tests de configuration Celery sans connexion au serveur Redis."""

from backend.app.celery_app import celery_app
from backend.app.tasks.retention import cleanup_expired_media
from backend.app.tasks.video import process_video_job


def test_celery_uses_redis_and_schedules_retention() -> None:
    """La queue Redis et le job planifié sont configurés au démarrage."""

    assert celery_app.conf.broker_url.startswith("redis://")
    assert celery_app.conf.result_backend.startswith("redis://")
    assert celery_app.conf.task_track_started is True
    assert "cleanup-expired-media-daily" in celery_app.conf.beat_schedule
    assert process_video_job.name == "backend.app.tasks.video.process_video_job"
    assert cleanup_expired_media.name == "backend.app.tasks.retention.cleanup_expired_media"
