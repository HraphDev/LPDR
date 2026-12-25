"""Tâche périodique de suppression des médias arrivés à expiration."""

from backend.app.celery_app import celery_app
from backend.app.core.config import get_settings, load_backend_config
from backend.app.database.session import SessionFactory
from backend.app.services.retention_service import RetentionService
from backend.app.storage_factory import build_file_manager


@celery_app.task(name="backend.app.tasks.retention.cleanup_expired_media")
def cleanup_expired_media() -> dict[str, int]:
    """Supprime les médias dont la date dépasse la durée de rétention."""

    settings = get_settings()
    config = load_backend_config()
    file_manager = build_file_manager(settings)
    with SessionFactory() as session:
        deleted = RetentionService().cleanup(
            session,
            file_manager,
            retention_days=config.retention.media_days,
        )
    return {"deleted_media": deleted}
