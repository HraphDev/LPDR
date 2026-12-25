"""Note de segmentation PyTorch appliquée aux candidats du treillis (décision d'équipe du 2026-12-21).

Le réseau dit si une boîte est un vrai caractère ; il ne dit jamais lequel. Les probabilités de classe restent
celles du SVM HOG : seules leurs masses sont pondérées par la note, le complément allant à `reject`.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np
import torch

from ml.segmentation import box_scorer as bs


class BoxScorer:
    """Charge le réseau figé et ajuste les probabilités SVM des candidats d'une plaque préparée."""

    def __init__(self, settings: Mapping[str, Any], project_root: str | Path) -> None:
        weights = Path(project_root) / str(settings["weights_path"])
        payload = weights.read_bytes()
        expected = settings.get("weights_sha256")
        if expected and hashlib.sha256(payload).hexdigest() != expected:
            raise ValueError(f"Empreinte du réseau de segmentation inattendue : {weights}")
        self.plate_height = int(settings["plate_height"])
        self.window_width = int(settings["window_width"])
        self.power = float(settings["power"])
        self.model = bs.BoxScorerNet(settings["channels"])
        self.model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
        self.model.to(bs.device()).eval()

    def scores(self, prepared: np.ndarray, boxes: Sequence[Sequence[int]]) -> np.ndarray:
        """Probabilité « vrai caractère » de chaque boîte, dans le repère de la plaque préparée."""
        small, scale = bs.resize_plate(np.asarray(prepared), self.plate_height)
        return bs.score(self.model, small, scale, np.asarray(boxes).reshape(-1, 4), self.window_width)

    def adjust(self, prepared: np.ndarray, boxes: Sequence[Sequence[int]], probabilities: np.ndarray,
               classes: Sequence[str]) -> np.ndarray:
        """Probabilités SVM pondérées par la note de boîte ; `reject` reçoit le complément."""
        return bs.combine(probabilities, self.scores(prepared, boxes), list(classes).index("reject"), self.power)
