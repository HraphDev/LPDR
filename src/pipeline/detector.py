"""YOLO11 plate localization adapter for the inference pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ultralytics import YOLO

from src.core.types import Detection


class PlateDetector:
    """Detect license plate bounding boxes without recognizing characters."""

    def __init__(self, weights_path: str, conf: float, imgsz: int, min_aspect_ratio: float = 0.0) -> None:
        """Load trained weights and configure confidence and input size."""
        self.weights_path = Path(weights_path)
        if not self.weights_path.is_file():
            raise FileNotFoundError(f"Poids YOLO absents : {self.weights_path}")
        if not 0.0 <= conf <= 1.0:
            raise ValueError("conf doit être compris entre 0 et 1")
        if imgsz <= 0:
            raise ValueError("imgsz doit être positif")
        self.conf = conf
        self.imgsz = imgsz
        self.min_aspect_ratio = min_aspect_ratio
        self.model = YOLO(str(self.weights_path))

    def detect(self, image: Any) -> list[Detection]:
        """Return detections sorted by confidence, or an empty list."""
        results = self.model.predict(
            source=image,
            conf=self.conf,
            imgsz=self.imgsz,
            verbose=False,
        )
        if not results:
            return []

        boxes = getattr(results[0], "boxes", None)
        if boxes is None or len(boxes) == 0:
            return []

        detections: list[Detection] = []
        for xyxy, confidence in zip(boxes.xyxy, boxes.conf, strict=False):
            coordinates = xyxy.tolist() if hasattr(xyxy, "tolist") else list(xyxy)
            score = float(confidence.item() if hasattr(confidence, "item") else confidence)
            x1, y1, x2, y2 = (round(float(value)) for value in coordinates[:4])
            if self.min_aspect_ratio > 0:
                w, h = x2 - x1, y2 - y1
                if h > 0 and w / h < self.min_aspect_ratio:
                    continue
            detections.append(Detection(bbox=(x1, y1, x2, y2), confidence=score))
        detections.sort(key=lambda detection: detection.confidence, reverse=True)
        return detections
