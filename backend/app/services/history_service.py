"""Préparation des réponses d'historique et d'analytics."""

from sqlalchemy.orm import Session

from backend.app.repositories.history_repository import HistoryRepository
from backend.app.schemas.history import (
    AnalyticsOverview,
    HistoryDetection,
    HistoryItem,
    PlateSearchItem,
)
from src.core.types import Status


class HistoryService:
    """Prépare les pages d'historique et de recherche."""

    def __init__(self, repository: type[HistoryRepository] = HistoryRepository) -> None:
        self._repository = repository

    def list_history(
        self,
        session: Session,
        user_id: int | None,
        limit: int,
        offset: int,
    ) -> tuple[list[HistoryItem], int]:
        """Liste les médias accessibles au compte."""

        media_files, total = self._repository.list_media(session, user_id, limit, offset)
        items = []
        for media in media_files:
            detections = [
                HistoryDetection(
                    id=item.id,
                    plate_text=item.plate_text,
                    confidence=item.confidence,
                    bbox=item.bbox,
                    status=item.status,
                )
                for item in media.detections
            ]
            job_status = media.processing_jobs[-1].job_status if media.processing_jobs else None
            if media.media_type == "video" and job_status != "completed":
                item_status = None
            elif not detections:
                item_status = Status.NO_PLATE_DETECTED
            elif any(item.status == Status.NOT_RECOGNIZED for item in detections):
                item_status = Status.NOT_RECOGNIZED
            elif any(item.status == Status.LOW_CONFIDENCE for item in detections):
                item_status = Status.LOW_CONFIDENCE
            else:
                item_status = Status.COMPLETED
            items.append(
                HistoryItem(
                    media_id=media.id,
                    filename=media.filename,
                    media_type=media.media_type,
                    upload_date=media.upload_date,
                    status=item_status,
                    job_status=job_status,
                    processing_time_ms=media.processing_time_ms,
                    detections=detections,
                )
            )
        return items, total

    def search(
        self,
        session: Session,
        user_id: int | None,
        query: str,
        limit: int,
        offset: int,
    ) -> tuple[list[PlateSearchItem], int]:
        """Recherche les plaques textuelles du compte."""

        detections, total = self._repository.search_detections(
            session, user_id, query, limit, offset
        )
        items = [
            PlateSearchItem(
                detection_id=item.id,
                media_id=item.media_id,
                plate_text=item.plate_text,
                confidence=item.confidence,
                bbox=item.bbox,
                status=item.status,
                timestamp=item.timestamp,
            )
            for item in detections
        ]
        return items, total


class AnalyticsService:
    """Calcule les statistiques de l'utilisateur ou de l'instance entière."""

    def __init__(self, repository: type[HistoryRepository] = HistoryRepository) -> None:
        self._repository = repository

    def overview(self, session: Session, user_id: int | None) -> AnalyticsOverview:
        """Retourne les compteurs et le taux observé de reconnaissances terminées."""

        counts = self._repository.overview(session, user_id)
        total = counts["total_detections"]
        status_counts = {
            Status.COMPLETED: counts["completed"],
            Status.LOW_CONFIDENCE: counts["low_confidence"],
            Status.NOT_RECOGNIZED: counts["not_recognized"],
            Status.NO_PLATE_DETECTED: counts["no_plate_uploads"],
        }
        return AnalyticsOverview(
            total_uploads=counts["total_uploads"],
            total_detections=total,
            completed_recognitions=counts["completed"],
            recognition_rate=(counts["completed"] / total if total else 0.0),
            status_counts=status_counts,
        )
