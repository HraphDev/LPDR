"""Orchestration de l'inférence image, du stockage et de la persistance."""

from __future__ import annotations

import logging
import math
import mimetypes
from typing import Any
from uuid import uuid4

import cv2
import numpy as np
from sqlalchemy.orm import Session

from backend.app.models import MediaFile, User
from backend.app.repositories.media_repository import (
    DetectionRepository,
    MediaRepository,
)
from src.core.types import PlateResult, Status
from src.pipeline.plate_extractor import extract_plate
from src.storage.file_manager import FileManager

LOGGER = logging.getLogger(__name__)
_ALLOWED_RESULT_STATUSES = {
    Status.COMPLETED,
    Status.LOW_CONFIDENCE,
    Status.NOT_RECOGNIZED,
}


class DetectionService:
    """Exécute le moteur image et écrit médias, crops et résultats."""

    def __init__(
        self,
        pipeline: Any,
        file_manager: FileManager,
        media_repository: type[MediaRepository] = MediaRepository,
        detection_repository: type[DetectionRepository] = DetectionRepository,
    ) -> None:
        self._pipeline = pipeline
        self._files = file_manager
        self._media = media_repository
        self._detections = detection_repository

    def process_image(
        self,
        session: Session,
        user: User,
        filename: str,
        content_type: str,
        content: bytes,
        image: np.ndarray,
    ) -> tuple[MediaFile, list[PlateResult], int]:
        """Analyse l'image, enregistre les objets puis valide la transaction SQL."""

        results, processing_time_ms = self._infer(image)
        self._validate_results(results)
        media_key = uuid4().hex
        extension = mimetypes.guess_extension(content_type) or ".bin"
        original_key = f"media/{media_key}/original{extension}"
        uploaded_keys: list[str] = []
        try:
            self._files.upload_bytes(original_key, content, content_type)
            uploaded_keys.append(original_key)
            media = self._media.add(
                session,
                user_id=user.id,
                filename=filename,
                object_key=original_key,
                media_type="image",
                content_type=content_type,
                size_bytes=len(content),
                processing_time_ms=processing_time_ms,
            )
            detection_rows: list[dict[str, Any]] = []
            for index, result in enumerate(results, start=1):
                crop_key = self._store_crop(image, result, media_key, index, uploaded_keys)
                x1, y1, x2, y2 = result.bbox
                detection_rows.append(
                    {
                        "plate_text": result.plate_text,
                        "confidence": result.confidence,
                        "crop_object_key": crop_key,
                        "bbox": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                        "status": result.status,
                    }
                )
            self._detections.add_results(session, media.id, detection_rows)
            session.commit()
            return media, results, processing_time_ms
        except Exception:
            session.rollback()
            for object_key in reversed(uploaded_keys):
                try:
                    self._files.delete_object(object_key)
                except Exception:
                    LOGGER.exception("Échec du nettoyage d'un objet après erreur SQL.")
            raise

    def _infer(self, image: np.ndarray) -> tuple[list[PlateResult], int]:
        """Lance le pipeline en utilisant sa mesure native si elle existe."""

        if hasattr(self._pipeline, "process_image_with_timing"):
            return self._pipeline.process_image_with_timing(image)
        import time

        started = time.perf_counter_ns()
        results = self._pipeline.process_image(image)
        elapsed_ms = round((time.perf_counter_ns() - started) / 1_000_000)
        return results, elapsed_ms

    @staticmethod
    def _validate_results(results: list[PlateResult]) -> None:
        """Vérifie les statuts, coordonnées et confiances produits par le moteur."""

        for result in results:
            if result.status not in _ALLOWED_RESULT_STATUSES:
                raise ValueError(f"Statut de plaque non autorisé : {result.status}")
            if not math.isfinite(result.confidence) or not 0.0 <= result.confidence <= 1.0:
                raise ValueError("La confiance de plaque doit être finie et comprise entre 0 et 1.")
            if len(result.bbox) != 4 or result.bbox[2] <= result.bbox[0] or result.bbox[3] <= result.bbox[1]:
                raise ValueError("La boîte de plaque doit avoir une largeur et une hauteur positives.")

    def _store_crop(
        self,
        image: np.ndarray,
        result: PlateResult,
        media_key: str,
        index: int,
        uploaded_keys: list[str],
    ) -> str | None:
        """Téléverse le crop de plaque correspondant au résultat."""

        crop = extract_plate(image, result.bbox, margin=0.0)
        if crop.size == 0:
            return None
        success, encoded = cv2.imencode(".jpg", crop)
        if not success:
            return None
        crop_key = f"media/{media_key}/crops/plate-{index:04d}.jpg"
        self._files.upload_bytes(crop_key, encoded.tobytes(), "image/jpeg")
        uploaded_keys.append(crop_key)
        return crop_key


def response_status(results: list[PlateResult]) -> str:
    """Agrège les statuts individuels sans masquer un résultat incertain."""

    if not results:
        return Status.NO_PLATE_DETECTED
    if any(result.status == Status.NOT_RECOGNIZED for result in results):
        return Status.NOT_RECOGNIZED
    if any(result.status == Status.LOW_CONFIDENCE for result in results):
        return Status.LOW_CONFIDENCE
    return Status.COMPLETED
