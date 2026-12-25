"""Rectify a plate crop from a detected four-corner contour."""

from __future__ import annotations

from collections.abc import Mapping

import cv2
import numpy as np


def _ordered_corners(points: np.ndarray) -> np.ndarray:
    """Order four corner points clockwise starting at the upper-left corner."""
    points = points.reshape(4, 2).astype(np.float32)
    center = points.mean(axis=0)
    angles = np.arctan2(points[:, 1] - center[1], points[:, 0] - center[0])
    ordered = points[np.argsort(angles)]
    start = int(np.argmin(ordered.sum(axis=1)))
    return np.roll(ordered, -start, axis=0)


def rectify_plate(
    plate_crop: np.ndarray,
    *,
    enabled: bool,
    min_contour_area_ratio: float,
    approximation_epsilon_ratio: float,
    canny_low_threshold: int,
    canny_high_threshold: int,
    min_aspect_ratio: float | None = None,
    max_aspect_ratio: float | None = None,
    deskew: Mapping[str, float | bool] | None = None,
) -> np.ndarray:
    """Rectifier le crop avec les seuils configurés, ou conserver l'original."""
    return rectify_with_transform(
        plate_crop, enabled=enabled, min_contour_area_ratio=min_contour_area_ratio,
        approximation_epsilon_ratio=approximation_epsilon_ratio,
        canny_low_threshold=canny_low_threshold, canny_high_threshold=canny_high_threshold,
        min_aspect_ratio=min_aspect_ratio, max_aspect_ratio=max_aspect_ratio,
        deskew=deskew,
    )[0]


def rectify_with_transform(
    plate_crop: np.ndarray,
    *,
    enabled: bool,
    min_contour_area_ratio: float,
    approximation_epsilon_ratio: float,
    canny_low_threshold: int,
    canny_high_threshold: int,
    min_aspect_ratio: float | None = None,
    max_aspect_ratio: float | None = None,
    deskew: Mapping[str, float | bool] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Perspective-correct the largest plausible quadrilateral or return the crop.

    Detection thresholds are explicit arguments sourced from the recognition
    configuration. Failure to find a valid quadrilateral is a normal fallback.
    """
    if not isinstance(plate_crop, np.ndarray) or plate_crop.ndim not in (2, 3):
        raise ValueError("plate_crop doit être un tableau NumPy 2D ou 3D")
    original = plate_crop.copy()
    identity = np.eye(3, dtype=np.float32)
    if not enabled:
        return original, identity
    height, width = plate_crop.shape[:2]
    if height < 2 or width < 2:
        return original, identity
    if not 0.0 <= min_contour_area_ratio <= 1.0:
        raise ValueError("min_contour_area_ratio doit être compris entre 0 et 1")
    if approximation_epsilon_ratio <= 0:
        raise ValueError("approximation_epsilon_ratio doit être positif")
    if canny_low_threshold < 0 or canny_high_threshold <= canny_low_threshold:
        raise ValueError("Seuils Canny invalides")
    if ((min_aspect_ratio is not None and min_aspect_ratio <= 0)
            or (max_aspect_ratio is not None and max_aspect_ratio <= 0)
            or (min_aspect_ratio is not None and max_aspect_ratio is not None and min_aspect_ratio > max_aspect_ratio)):
        raise ValueError("Ratios de rectification invalides")

    gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY) if plate_crop.ndim == 3 else plate_crop
    edges = cv2.Canny(gray, canny_low_threshold, canny_high_threshold)
    contours, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    min_area = height * width * min_contour_area_ratio
    candidates: list[tuple[float, np.ndarray]] = []
    for contour in contours:
        area = float(cv2.contourArea(contour))
        if area < min_area:
            continue
        perimeter = cv2.arcLength(contour, True)
        polygon = cv2.approxPolyDP(contour, approximation_epsilon_ratio * perimeter, True)
        if len(polygon) == 4 and cv2.isContourConvex(polygon):
            corners = _ordered_corners(polygon)
            top_left, top_right, bottom_right, bottom_left = corners
            plate_width = max(np.linalg.norm(top_right - top_left), np.linalg.norm(bottom_right - bottom_left))
            plate_height = max(np.linalg.norm(bottom_left - top_left), np.linalg.norm(bottom_right - top_right))
            if plate_height == 0:
                continue
            ratio = plate_width / plate_height
            if ((min_aspect_ratio is not None and ratio < min_aspect_ratio)
                    or (max_aspect_ratio is not None and ratio > max_aspect_ratio)):
                continue
            candidates.append((area, polygon))
    if not candidates:
        if deskew and deskew.get("enabled"):
            return _deskew_with_transform(original, edges, deskew)
        return original, identity

    _, polygon = max(candidates, key=lambda candidate: candidate[0])
    corners = _ordered_corners(polygon)
    top_left, top_right, bottom_right, bottom_left = corners
    target_width = round(max(np.linalg.norm(top_right - top_left), np.linalg.norm(bottom_right - bottom_left)))
    target_height = round(max(np.linalg.norm(bottom_left - top_left), np.linalg.norm(bottom_right - top_right)))
    if target_width < 2 or target_height < 2:
        return original, identity

    destination = np.array(
        [[0, 0], [target_width - 1, 0], [target_width - 1, target_height - 1], [0, target_height - 1]],
        dtype=np.float32,
    )
    transform = cv2.getPerspectiveTransform(corners, destination)
    return cv2.warpPerspective(plate_crop, transform, (target_width, target_height)), transform


def _deskew_with_transform(
    image: np.ndarray, edges: np.ndarray, settings: Mapping[str, float | bool],
) -> tuple[np.ndarray, np.ndarray]:
    """Repli sur les longues lignes cohérentes quand le contour de plaque est ouvert."""
    height, width = image.shape[:2]
    for name in ("votes_width_ratio", "min_line_width_ratio", "max_gap_width_ratio", "minimum_consensus"):
        if not 0 < float(settings[name]) <= 1:
            raise ValueError(f"Seuil de redressement invalide : {name}")
    if not 0 < float(settings["minimum_angle"]) < float(settings["maximum_angle"]) < 90:
        raise ValueError("Plage d'angles de redressement invalide")
    if float(settings["angle_tolerance"]) <= 0:
        raise ValueError("Tolérance angulaire invalide")
    identity = np.eye(3, dtype=np.float32)
    lines = cv2.HoughLinesP(
        edges, 1, np.pi / 180, max(1, round(width * float(settings["votes_width_ratio"]))),
        minLineLength=max(1, round(width * float(settings["min_line_width_ratio"]))),
        maxLineGap=max(1, round(width * float(settings["max_gap_width_ratio"]))),
    )
    if lines is None:
        return image.copy(), identity
    candidates = []
    for x1, y1, x2, y2 in lines.reshape(-1, 4):
        angle = float(np.degrees(np.arctan2(float(y2 - y1), float(x2 - x1))))
        angle = (angle + 90) % 180 - 90
        if abs(angle) <= float(settings["maximum_angle"]):
            candidates.append((angle, float(np.hypot(x2 - x1, y2 - y1))))
    if not candidates:
        return image.copy(), identity
    values = np.array(candidates)
    center = float(np.median(values[:, 0]))
    coherent = np.abs(values[:, 0] - center) <= float(settings["angle_tolerance"])
    if values[coherent, 1].sum() / values[:, 1].sum() < float(settings["minimum_consensus"]):
        return image.copy(), identity
    angle = float(np.average(values[coherent, 0], weights=values[coherent, 1]))
    if abs(angle) < float(settings["minimum_angle"]):
        return image.copy(), identity
    rotation = cv2.getRotationMatrix2D((width / 2, height / 2), angle, 1.0)
    new_width = int(np.ceil(abs(rotation[0, 0]) * width + abs(rotation[0, 1]) * height))
    new_height = int(np.ceil(abs(rotation[0, 1]) * width + abs(rotation[0, 0]) * height))
    rotation[0, 2] += (new_width - width) / 2
    rotation[1, 2] += (new_height - height) / 2
    transform = np.vstack([rotation, [0, 0, 1]])
    return cv2.warpPerspective(image, transform, (new_width, new_height), borderMode=cv2.BORDER_REPLICATE), transform
