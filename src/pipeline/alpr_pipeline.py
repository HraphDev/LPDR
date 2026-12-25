"""Compose injected detection and recognition components for one image."""

from __future__ import annotations

import time
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import cv2
import yaml

from src.core.types import PlateResult, RecognitionResult, Status
from src.pipeline.plate_extractor import extract_plate

ALLOWED_STATUSES = {
    Status.COMPLETED,
    Status.LOW_CONFIDENCE,
    Status.NOT_RECOGNIZED,
    Status.NO_PLATE_DETECTED,
}


class ALPRPipeline:
    """Run plate detection followed by crop extraction and recognition."""

    def __init__(
        self,
        detector: Any,
        recognizer: Any,
        config_path: str | Path | None = None,
        close_up: Mapping[str, Any] | None = None,
    ) -> None:
        """Inject detector/recognizer and read the crop margin from configuration.

        `close_up` enables a second framing for photos taken so close that the plate fills
        the picture: the detector then sees the same photo surrounded by a gray margin.
        """
        self.detector = detector
        self.recognizer = recognizer
        if config_path is None:
            config_path = Path(__file__).resolve().parents[2] / "configs/recognition.yaml"
        config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
        self.crop_margin = float(config["crop"]["margin_ratio"])
        if self.crop_margin < 0:
            raise ValueError("crop.margin_ratio doit être positif ou nul")
        self.close_up_margin = self.close_up_min_width = self.close_up_min_gain = None
        if close_up is not None and close_up.get("enabled", False):
            self.close_up_margin = float(close_up["margin_ratio"])
            self.close_up_min_width = float(close_up["min_width_ratio"])
            self.close_up_min_gain = float(close_up["min_width_gain"])
            if self.close_up_margin <= 0 or not 0.0 < self.close_up_min_width <= 1.0 or self.close_up_min_gain <= 1.0:
                raise ValueError("close_up : marge > 0, min_width_ratio dans ]0, 1] et min_width_gain > 1 attendus")

    def process_image(self, image: Any) -> list[PlateResult]:
        """Return one result per detected plate; an empty detection gives an empty list."""
        results, _ = self.process_image_with_timing(image)
        return results

    def process_image_with_timing(self, image: Any) -> tuple[list[PlateResult], int]:
        """Process an image and return results plus elapsed time in milliseconds."""
        started = time.perf_counter_ns()
        results = self._read_plates(image, [item.bbox for item in self.detector.detect(image)])
        if self._looks_like_close_up(image, results):
            results = self._with_close_up(image, results)
        elapsed_ms = round((time.perf_counter_ns() - started) / 1_000_000)
        return results, elapsed_ms

    def _read_plates(self, image: Any, boxes: list[tuple[int, int, int, int]]) -> list[PlateResult]:
        """Crop and recognize every box."""
        results: list[PlateResult] = []
        for bbox in boxes:
            crop = extract_plate(image, bbox, margin=self.crop_margin)
            if crop.size == 0:
                recognition = RecognitionResult("", 0.0, Status.NOT_RECOGNIZED)
            else:
                recognition = self.recognizer.recognize(crop)
            if recognition.status not in ALLOWED_STATUSES:
                raise ValueError(f"Statut de reconnaissance non autorisé : {recognition.status}")
            results.append(
                PlateResult(
                    bbox=bbox,
                    plate_text=recognition.text,
                    confidence=float(recognition.confidence),
                    status=recognition.status,
                )
            )
        return results

    def _is_wide(self, image: Any, item: PlateResult) -> bool:
        """Tell whether a box takes a large part of the photo width."""
        return _width(item.bbox) >= self.close_up_min_width * image.shape[1]

    def _looks_like_close_up(self, image: Any, results: list[PlateResult]) -> bool:
        """Tell whether the photo may be so close that the detector cut the plate."""
        return self.close_up_margin is not None and any(self._is_wide(image, item) for item in results)

    def _with_close_up(self, image: Any, results: list[PlateResult]) -> list[PlateResult]:
        """Detect again with a margin; only plates that are fully read replace a first result.

        A plate already read is read again only when the new box is clearly wider: the first
        box may have cut a character. Pieces of a plate that was read are then dropped.
        """
        height, width = image.shape[:2]
        pad_x, pad_y = round(width * self.close_up_margin), round(height * self.close_up_margin)
        padded = cv2.copyMakeBorder(
            image, pad_y, pad_y, pad_x, pad_x, cv2.BORDER_CONSTANT, value=(114, 114, 114))
        boxes = []
        for detection in self.detector.detect(padded):
            x1, y1, x2, y2 = detection.bbox
            box = (max(0, x1 - pad_x), max(0, y1 - pad_y), min(width, x2 - pad_x), min(height, y2 - pad_y))
            if box[2] <= box[0] or box[3] <= box[1]:
                continue
            inside = [item for item in results if _center_in(item.bbox, box)]
            already_read = [_width(item.bbox) for item in inside if item.status == Status.COMPLETED]
            if any(self._is_wide(image, item) for item in inside) and (
                    not already_read or _width(box) >= self.close_up_min_gain * max(already_read)):
                boxes.append(box)
        read = [item for item in self._read_plates(image, boxes) if item.status == Status.COMPLETED]
        merged = read + [item for item in results if not any(_center_in(item.bbox, new.bbox) for new in read)]
        return [item for item in merged if not any(
            other.status == Status.COMPLETED and _width(other.bbox) > _width(item.bbox)
            and _center_in(item.bbox, other.bbox) for other in merged)]


def _width(box: tuple[int, int, int, int]) -> int:
    """Return the box width in pixels."""
    return box[2] - box[0]


def _center_in(inner: tuple[int, int, int, int], outer: tuple[int, int, int, int]) -> bool:
    """Tell whether the center of one box lies inside another."""
    x, y = (inner[0] + inner[2]) / 2, (inner[1] + inner[3]) / 2
    return outer[0] <= x <= outer[2] and outer[1] <= y <= outer[3]
