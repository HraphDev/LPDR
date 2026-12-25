"""Contrats HTTP pour les traitements asynchrones vidéo."""

from typing import Literal

from pydantic import BaseModel

from backend.app.schemas.detection import PlateDetectionResponse


class VideoJobResponse(BaseModel):
    """État du job et lectures agrégées par track IoU."""

    detection_id: int
    job_id: int
    job_status: Literal["pending", "running", "completed", "failed"]
    detections: list[PlateDetectionResponse]
    processing_time_ms: int | None
