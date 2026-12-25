"""Traitement des frames avec le tracker IoU et le vote sans YOLO tracking."""

from __future__ import annotations

import time
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np

from src.core.types import Detection, PlateResult
from src.pipeline.plate_extractor import extract_plate
from src.pipeline.tracker import IoUTracker
from src.pipeline.video_voter import TrackVoteAggregator


@dataclass(frozen=True)
class VideoTrackResult:
    """Lecture agrégée et dernière boîte observée pour un track IoU."""

    track_id: int
    result: PlateResult
    crop_jpeg: bytes | None


@dataclass(frozen=True)
class VideoProcessingResult:
    """Résultats finaux et temps cumulé du pipeline par frame."""

    tracks: tuple[VideoTrackResult, ...]
    processing_time_ms: int
    frame_count: int


class VideoFrameProcessor:
    """Associe les plaques frame par frame et agrège leurs lectures."""

    def __init__(
        self,
        pipeline: Any,
        tracking_config: Mapping[str, Any],
        vote_config: Mapping[str, Any],
    ) -> None:
        self._pipeline = pipeline
        self._tracker = IoUTracker(
            iou_threshold=float(tracking_config["iou_threshold"]),
            max_missed_frames=int(tracking_config["max_missed_frames"]),
        )
        self._voter = TrackVoteAggregator(vote_config)

    def process_frames(self, frames: Iterable[np.ndarray]) -> VideoProcessingResult:
        """Traite toutes les frames et retourne un résultat par track observé."""

        latest_boxes: dict[int, tuple[int, int, int, int]] = {}
        latest_crops: dict[int, bytes | None] = {}
        elapsed_ms = 0
        frame_count = 0
        for frame in frames:
            frame_count += 1
            results, frame_time_ms = self._process_frame(frame)
            elapsed_ms += frame_time_ms
            detections = [Detection(result.bbox, result.confidence) for result in results]
            assignments = self._tracker.update(detections)
            for assignment, result in zip(assignments, results, strict=True):
                track_id = assignment.track_id
                self._voter.add(track_id, result)
                latest_boxes[track_id] = result.bbox
                latest_crops[track_id] = self._crop_jpeg(frame, result.bbox)

        track_votes = self._voter.finalize_all()
        tracks = tuple(
            VideoTrackResult(
                track_id=track_id,
                result=PlateResult(
                    bbox=latest_boxes[track_id],
                    plate_text=vote.text,
                    confidence=vote.confidence,
                    status=vote.status,
                ),
                crop_jpeg=latest_crops.get(track_id),
            )
            for track_id, vote in track_votes.items()
        )
        return VideoProcessingResult(tracks, elapsed_ms, frame_count)

    def _process_frame(self, frame: np.ndarray) -> tuple[list[PlateResult], int]:
        """Appelle le pipeline et mesure aussi les implémentations sans timer."""

        if hasattr(self._pipeline, "process_image_with_timing"):
            return self._pipeline.process_image_with_timing(frame)
        started = time.perf_counter_ns()
        results = self._pipeline.process_image(frame)
        elapsed = round((time.perf_counter_ns() - started) / 1_000_000)
        return results, elapsed

    @staticmethod
    def _crop_jpeg(frame: np.ndarray, bbox: tuple[int, int, int, int]) -> bytes | None:
        """Encode la dernière plaque observée pour son stockage MinIO."""

        crop = extract_plate(frame, bbox, margin=0.0)
        if crop.size == 0:
            return None
        success, encoded = cv2.imencode(".jpg", crop)
        return encoded.tobytes() if success else None
