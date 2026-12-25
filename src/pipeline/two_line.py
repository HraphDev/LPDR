"""Plaques sur deux lignes : remise sur une seule ligne avant lecture.

Décision d'équipe du 2026-12-22 : une plaque presque carrée, coupée par une barre horizontale,
est découpée à cette barre puis recollée en [ligne du bas | ligne du haut]. On obtient l'ordre
d'une plaque à une ligne (série | lettre | province) ; la lecture, les règles de format et
l'accord des deux lecteurs restent inchangés. Aucun caractère n'est deviné ici.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import cv2
import numpy as np


class TwoLineFlattener:
    """Détecte une plaque à deux lignes et la remet sur une ligne, sinon ne fait rien."""

    def __init__(self, settings: Mapping[str, Any]) -> None:
        self.max_aspect_ratio = float(settings["max_aspect_ratio"])
        low, high = settings["separator_band"]
        self.band = (float(low), float(high))
        self.min_separator_darkness = float(settings["min_separator_darkness"])
        self.inner_margin = float(settings.get("inner_margin", 0.1))
        self.min_row_fraction = float(settings.get("min_row_fraction", 0.25))
        if not 0.0 < self.band[0] < self.band[1] < 1.0:
            raise ValueError("two_line.separator_band doit être dans ]0, 1[ et croissant")
        if not 0.0 < self.min_separator_darkness <= 1.0:
            raise ValueError("two_line.min_separator_darkness doit être dans ]0, 1]")
        if self.max_aspect_ratio <= 0:
            raise ValueError("two_line.max_aspect_ratio doit être positif")

    def separator_row(self, plate_crop: np.ndarray) -> int | None:
        """Renvoie la rangée de la barre du milieu, ou None si la plaque n'est pas à deux lignes."""
        if plate_crop.ndim < 2 or plate_crop.size == 0:
            return None
        height, width = plate_crop.shape[:2]
        if height < 8 or width / height > self.max_aspect_ratio:
            return None
        gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY) if plate_crop.ndim == 3 else plate_crop
        threshold, _ = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        dark = gray < threshold
        left, right = int(width * self.inner_margin), int(width * (1 - self.inner_margin))
        inner = dark[:, left:max(right, left + 1)]
        first, last = int(height * self.band[0]), int(height * self.band[1])
        if last <= first:
            return None
        darkness = inner[first:last].mean(axis=1)
        row = first + int(np.argmax(darkness))
        if float(darkness.max()) < self.min_separator_darkness:
            return None
        if min(row, height - row) < height * self.min_row_fraction:
            return None
        return row

    def flatten(self, plate_crop: np.ndarray) -> np.ndarray | None:
        """Renvoie la plaque sur une ligne [bas | haut], ou None si elle n'est pas à deux lignes."""
        row = self.separator_row(plate_crop)
        if row is None:
            return None
        top, bottom = plate_crop[: max(1, row - 1)], plate_crop[row + 2:]
        if top.shape[0] == 0 or bottom.shape[0] == 0:
            return None
        height = max(top.shape[0], bottom.shape[0])

        def fit(part: np.ndarray) -> np.ndarray:
            return cv2.resize(part, (max(1, round(part.shape[1] * height / part.shape[0])), height))

        return np.hstack([fit(bottom), fit(top)])
