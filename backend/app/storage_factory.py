"""Construction de l'adaptateur MinIO depuis les secrets d'environnement."""

from backend.app.core.config import Settings, get_settings
from src.storage.file_manager import FileManager


def build_file_manager(settings: Settings | None = None) -> FileManager:
    """Construit un client MinIO ou signale les paramètres manquants."""

    current_settings = settings or get_settings()
    access_key = current_settings.minio_access_key.get_secret_value()
    secret_key = current_settings.minio_secret_key.get_secret_value()
    if not access_key or not secret_key:
        raise ValueError("MINIO_ACCESS_KEY et MINIO_SECRET_KEY doivent être configurés.")
    return FileManager(
        endpoint=current_settings.minio_endpoint,
        access_key=access_key,
        secret_key=secret_key,
        bucket=current_settings.minio_bucket,
        secure=current_settings.minio_secure,
    )
