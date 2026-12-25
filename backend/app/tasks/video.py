"""Tâche Celery de traitement vidéo par frames."""

from __future__ import annotations

import logging
import math
import mimetypes
from collections.abc import Iterator
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

import cv2
import numpy as np
import yaml
from sqlalchemy import delete

from backend.app.celery_app import celery_app
from backend.app.core.config import PROJECT_ROOT, get_settings, load_backend_config
from backend.app.database.session import SessionFactory
from backend.app.models import Detection, MediaFile, ProcessingJob
from backend.app.pipeline_factory import build_pipeline
from backend.app.repositories.media_repository import DetectionRepository
from backend.app.services.video_processor import VideoFrameProcessor
from backend.app.storage_factory import build_file_manager

LOGGER = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _get_worker_pipeline():
    """Charge le moteur une seule fois dans le processus Celery courant."""

    return build_pipeline()


def _iter_video_frames(
    video_path: Path,
    *,
    max_duration_seconds: float,
    max_frames: int,
) -> Iterator[np.ndarray]:
    """Stream frames while enforcing configured duration and frame-count caps."""

    capture = cv2.VideoCapture(str(video_path))
    try:
        if not capture.isOpened():
            raise ValueError("OpenCV ne peut pas ouvrir la vidéo stockée.")
        fps = float(capture.get(cv2.CAP_PROP_FPS))
        declared_frames = float(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        if math.isfinite(declared_frames) and declared_frames > max_frames:
            raise ValueError(f"La vidéo dépasse la limite de {max_frames} frames.")
        if (
            math.isfinite(declared_frames)
            and math.isfinite(fps)
            and declared_frames > 0
            and fps > 0
            and declared_frames / fps > max_duration_seconds
        ):
            raise ValueError(
                f"La vidéo dépasse la durée maximale de {max_duration_seconds:g} secondes."
            )
        frames_read = 0
        while True:
            success, frame = capture.read()
            if not success:
                break
            frames_read += 1
            if frames_read > max_frames:
                raise ValueError(f"La vidéo dépasse la limite de {max_frames} frames.")
            if math.isfinite(fps) and fps > 0 and frames_read / fps > max_duration_seconds:
                raise ValueError(
                    f"La vidéo dépasse la durée maximale de {max_duration_seconds:g} secondes."
                )
            yield frame
    finally:
        capture.release()


def _load_video_config() -> dict[str, Any]:
    """Charge les paramètres IoU et de vote vidéo."""

    with (PROJECT_ROOT / "configs/video.yaml").open(encoding="utf-8") as stream:
        payload = yaml.safe_load(stream)
    if not isinstance(payload, dict):
        raise TypeError("Configuration vidéo invalide.")
    return payload


@celery_app.task(name="backend.app.tasks.video.process_video_job")
def process_video_job(job_id: int) -> dict[str, int | str]:
    """Traite une vidéo MinIO et persiste un résultat agrégé par track."""

    with SessionFactory() as session:
        job = session.get(ProcessingJob, job_id)
        if job is None:
            raise LookupError(f"Job vidéo {job_id} introuvable.")
        if job.job_status == "completed":
            return {"job_id": job_id, "job_status": job.job_status}
        media = session.get(MediaFile, job.media_id)
        if media is None:
            raise LookupError(f"Média du job vidéo {job_id} introuvable.")
        media_id = media.id
        object_key = media.object_key
        content_type = media.content_type
        job.job_status = "running"
        job.started_at = datetime.now(UTC)
        job.error_message = None
        session.commit()

    uploaded_crops: list[str] = []
    file_manager = None
    try:
        file_manager = build_file_manager(get_settings())
        content = file_manager.download_bytes(object_key)
        video_limits = load_backend_config().video
        temp_dir = PROJECT_ROOT / "data/processed/backend_tmp"
        temp_dir.mkdir(parents=True, exist_ok=True)
        suffix = mimetypes.guess_extension(content_type) or ".video"
        with NamedTemporaryFile(mode="wb", suffix=suffix, dir=temp_dir) as video_file:
            video_file.write(content)
            video_file.flush()
            config = _load_video_config()
            processor = VideoFrameProcessor(
                _get_worker_pipeline(),
                config["tracking"],
                config["vote"],
            )
            result = processor.process_frames(
                _iter_video_frames(
                    Path(video_file.name),
                    max_duration_seconds=video_limits.max_duration_seconds,
                    max_frames=video_limits.max_frames,
                )
            )
        if result.frame_count == 0:
            raise ValueError("Aucune frame exploitable dans la vidéo.")

        detection_rows = []
        for track in result.tracks:
            crop_key = None
            if track.crop_jpeg:
                crop_key = f"media/{media_id}/crops/track-{track.track_id:04d}.jpg"
                file_manager.upload_bytes(crop_key, track.crop_jpeg, "image/jpeg")
                uploaded_crops.append(crop_key)
            x1, y1, x2, y2 = track.result.bbox
            detection_rows.append(
                {
                    "track_id": str(track.track_id),
                    "plate_text": track.result.plate_text,
                    "confidence": track.result.confidence,
                    "crop_object_key": crop_key,
                    "bbox": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                    "status": track.result.status,
                }
            )

        with SessionFactory() as session:
            job = session.get(ProcessingJob, job_id)
            media = session.get(MediaFile, media_id)
            if job is None or media is None:
                raise LookupError("Le job ou le média a été supprimé pendant le traitement.")
            session.execute(delete(Detection).where(Detection.media_id == media_id))
            DetectionRepository.add_results(session, media_id, detection_rows)
            media.processing_time_ms = result.processing_time_ms
            job.job_status = "completed"
            job.completed_at = datetime.now(UTC)
            job.error_message = None
            session.commit()
        return {
            "job_id": job_id,
            "job_status": "completed",
            "frame_count": result.frame_count,
            "track_count": len(result.tracks),
        }
    except Exception as exc:
        if file_manager is not None:
            for object_key in uploaded_crops:
                try:
                    file_manager.delete_object(object_key)
                except Exception:
                    LOGGER.exception("Échec du nettoyage d'un crop vidéo temporaire.")
        with SessionFactory() as session:
            job = session.get(ProcessingJob, job_id)
            if job is not None:
                job.job_status = "failed"
                job.completed_at = datetime.now(UTC)
                job.error_message = str(exc)[:1000]
                session.commit()
        LOGGER.exception("Échec du traitement vidéo pour le job %s.", job_id)
        raise
