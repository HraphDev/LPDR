"""Plaques marocaines avec le code « MA » à gauche (modèle 2026) : coupe à la barre qui suit « MA ».

Essai accepté par l'utilisateur le 2026-12-22. Le code « MA » est ignoré : le reste (série | lettre |
province) est relu comme une plaque normale. La coupe n'est tentée que si le troisième lecteur lit
lui-même « MA » suivi de la série, et la série relue doit être identique. Aucun caractère n'est deviné ici.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

import cv2
import numpy as np

_MA_PREFIX = re.compile(r"^\W*M\s*A[\s|]*(?=[0-9])", re.IGNORECASE)


def split_ma_prefix(text: str) -> tuple[bool, str]:
    """Indique si le texte commence par « MA » suivi de chiffres, et renvoie le texte sans ce code."""
    rest, count = _MA_PREFIX.subn("", text)
    return bool(count), rest


def leading_serial(text: str) -> str:
    """Renvoie les chiffres du début du texte."""
    return re.match(r"[0-9]*", text).group()


class MaPlateCutter:
    """Trouve la barre verticale qui suit « MA » et enlève tout ce qui est à sa gauche."""

    def __init__(self, settings: Mapping[str, Any]) -> None:
        low, high = (float(value) for value in settings["bar_band"])
        self.band = (low, high)
        self.min_bar_darkness = float(settings["min_bar_darkness"])
        if not 0.0 < low < high < 1.0:
            raise ValueError("ma_plate.bar_band doit être dans ]0, 1[ et croissant")
        if not 0.0 < self.min_bar_darkness <= 1.0:
            raise ValueError("ma_plate.min_bar_darkness doit être dans ]0, 1]")

    def cut(self, plate_crop: np.ndarray) -> np.ndarray | None:
        """Renvoie la plaque à droite de la première barre de la bande, ou None sans barre."""
        if plate_crop.ndim < 2 or min(plate_crop.shape[:2]) < 8:
            return None
        height, width = plate_crop.shape[:2]
        gray = cv2.cvtColor(plate_crop, cv2.COLOR_BGR2GRAY) if plate_crop.ndim == 3 else plate_crop
        threshold, _ = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        darkness = (gray <= threshold)[height // 4: height * 3 // 4].mean(axis=0)
        first, last = int(width * self.band[0]), int(width * self.band[1])
        bars = np.flatnonzero(darkness[first:last] >= self.min_bar_darkness)
        if bars.size == 0:
            return None
        end = first + int(bars[0])
        while end < width and darkness[end] >= self.min_bar_darkness / 2:
            end += 1
        rest = plate_crop[:, end + 1:]
        return rest if rest.shape[1] >= width // 2 else None
