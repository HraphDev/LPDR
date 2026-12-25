"""Contrats HTTP de l'historique et des statistiques."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, computed_field

from backend.app.province import province_name


class HistoryDetection(BaseModel):
    """Plaque associée à un média dans l'historique."""

    id: int
    plate_text: str
    confidence: float
    bbox: dict[str, int]
    status: str

    @computed_field
    @property
    def province(self) -> str | None:
        """Préfecture ou province du code de fin de plaque, à titre d'information."""

        return province_name(self.plate_text)


class HistoryItem(BaseModel):
    """Média traité et ses résultats de détection."""

    media_id: int
    filename: str
    media_type: str
    upload_date: datetime
    status: str | None
    job_status: Literal["pending", "running", "completed", "failed"] | None = None
    processing_time_ms: int | None = None
    detections: list[HistoryDetection]


class HistoryPage(BaseModel):
    """Page de l'historique d'un compte."""

    items: list[HistoryItem]
    total: int
    limit: int
    offset: int


class PlateSearchItem(BaseModel):
    """Détection correspondant à une recherche de texte."""

    detection_id: int
    media_id: int
    plate_text: str
    confidence: float
    bbox: dict[str, int]
    status: str
    timestamp: datetime

    @computed_field
    @property
    def province(self) -> str | None:
        """Préfecture ou province du code de fin de plaque, à titre d'information."""

        return province_name(self.plate_text)


class PlateSearchPage(BaseModel):
    """Page de résultats d'une recherche textuelle."""

    items: list[PlateSearchItem]
    total: int
    query: str
    limit: int
    offset: int


class AnalyticsOverview(BaseModel):
    """Agrégats d'activité sur le périmètre de l'utilisateur."""

    total_uploads: int
    total_detections: int
    completed_recognitions: int
    recognition_rate: float
    status_counts: dict[str, int]
