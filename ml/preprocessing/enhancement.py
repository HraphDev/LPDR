"""Improve plate crop contrast and apply light denoising."""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np


def enhance_plate(
    plate_image: np.ndarray,
    *,
    clahe: dict[str, Any],
    denoise: dict[str, Any],
) -> np.ndarray:
    """Apply configured CLAHE and non-local means denoising without mutating input."""
    if not isinstance(plate_image, np.ndarray) or plate_image.ndim not in (2, 3):
        raise ValueError("plate_image doit être un tableau NumPy 2D ou 3D")
    if plate_image.dtype != np.uint8:
        raise ValueError("plate_image doit être au format uint8")
    image = plate_image.copy()

    if clahe.get("enabled", False):
        tile_grid = tuple(int(value) for value in clahe["tile_grid_size"])
        if len(tile_grid) != 2 or any(value <= 0 for value in tile_grid):
            raise ValueError("tile_grid_size doit contenir deux entiers positifs")
        if float(clahe["clip_limit"]) <= 0:
            raise ValueError("clip_limit doit être positif")
        operation = cv2.createCLAHE(
            clipLimit=float(clahe["clip_limit"]),
            tileGridSize=tile_grid,
        )
        if image.ndim == 2:
            image = operation.apply(image)
        else:
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            lab[:, :, 0] = operation.apply(lab[:, :, 0])
            image = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    if denoise.get("enabled", False):
        strength = int(denoise["strength"])
        template = int(denoise["template_window_size"])
        search = int(denoise["search_window_size"])
        if strength < 0 or template <= 0 or search <= 0 or template % 2 == 0 or search % 2 == 0:
            raise ValueError("Paramètres de débruitage invalides; les fenêtres doivent être positives et impaires")
        if image.ndim == 2:
            image = cv2.fastNlMeansDenoising(image, None, strength, template, search)
        else:
            image = cv2.fastNlMeansDenoisingColored(image, None, strength, strength, template, search)
    return image
