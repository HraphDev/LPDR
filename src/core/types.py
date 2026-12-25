"""Shared data contracts for the M-ALPR inference pipeline."""

from dataclasses import dataclass
from typing import Any


class Status:
    """Supported recognition result statuses."""

    COMPLETED = "completed"
    LOW_CONFIDENCE = "low_confidence"
    NOT_RECOGNIZED = "not_recognized"
    NO_PLATE_DETECTED = "no_plate_detected"


@dataclass(frozen=True)
class Detection:
    """One plate detection with pixel coordinates (x1, y1, x2, y2)."""

    bbox: tuple[int, int, int, int]
    confidence: float


@dataclass(frozen=True)
class CharImage:
    """Segmented character image and its pixel-space box inside the plate crop."""

    image: Any
    bbox: tuple[int, int, int, int]
    line_index: int


@dataclass(frozen=True)
class ValidationResult:
    """Format validation decision for a predicted character sequence."""

    is_valid: bool
    text: str
    reason: str
    status: str


@dataclass(frozen=True)
class RecognitionResult:
    """Recognition output with the weakest per-character confidence."""

    text: str
    confidence: float
    status: str


@dataclass(frozen=True)
class PlateResult:
    """Detection and recognition result for one plate in an input image."""

    bbox: tuple[int, int, int, int]
    plate_text: str
    confidence: float
    status: str


@dataclass(frozen=True)
class TrackAssignment:
    """Association between a frame detection and a local IoU track ID."""

    track_id: int
    detection: Detection
