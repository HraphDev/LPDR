"""Extract a plate crop from an image using pixel-space detection bounds."""

from __future__ import annotations

import math

import numpy as np


def extract_plate(
    image: np.ndarray,
    bbox: tuple[int, int, int, int],
    margin: float = 0.05,
) -> np.ndarray:
    """Return a copied plate crop with a proportional margin, clipped to image bounds.

    ``margin`` is a fraction of the box width and height (for example ``0.05``
    adds five percent on every side). If the valid box does not overlap the
    image, the returned array is empty but preserves the input channel shape.
    """
    if not isinstance(image, np.ndarray) or image.ndim not in (2, 3):
        raise ValueError("image doit être un tableau NumPy 2D ou 3D")
    if not math.isfinite(margin) or margin < 0:
        raise ValueError("margin doit être un nombre positif ou nul")
    if len(bbox) != 4:
        raise ValueError("bbox doit contenir x1, y1, x2, y2")

    x1, y1, x2, y2 = bbox
    if x2 <= x1 or y2 <= y1:
        raise ValueError("bbox doit avoir une largeur et une hauteur positives")

    box_width = x2 - x1
    box_height = y2 - y1
    margin_x = math.ceil(box_width * margin)
    margin_y = math.ceil(box_height * margin)
    image_height, image_width = image.shape[:2]
    left = max(0, x1 - margin_x)
    top = max(0, y1 - margin_y)
    right = min(image_width, x2 + margin_x)
    bottom = min(image_height, y2 + margin_y)
    return image[top:bottom, left:right].copy()
