"""Application Celery configurée pour Redis et la rétention planifiée."""

from celery import Celery
from celery.schedules import crontab

from backend.app.core.config import get_settings, load_backend_config

settings = get_settings()
backend_config = load_backend_config()

celery_app = Celery(
    "m_alpr",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "backend.app.tasks.video",
        "backend.app.tasks.retention",
    ],
)
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    beat_schedule={
        "cleanup-expired-media-daily": {
            "task": "backend.app.tasks.retention.cleanup_expired_media",
            "schedule": crontab(hour=backend_config.retention.cleanup_hour_utc, minute=0),
        }
    },
)
