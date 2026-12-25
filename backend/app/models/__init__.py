"""Modèles relationnels du backend."""

from backend.app.models.entities import (
    Detection,
    MediaFile,
    ModelVersion,
    ProcessingJob,
    User,
)

__all__ = ["Detection", "MediaFile", "ModelVersion", "ProcessingJob", "User"]
