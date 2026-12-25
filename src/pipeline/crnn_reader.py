"""Second lecteur CRNN (décision d'équipe du 2026-12-21) : lit la plaque préparée entière, sans SVM ni boîtes.

Le lecteur principal reste le treillis SVM. `rule: agree` : une plaque n'est acceptée que si les deux lecteurs
donnent exactement la même suite de codes. `rule: agree_or_primary` : accord, ou lecteur principal seul au-dessus
de `recognition.min_character_confidence`.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np
import torch

from ml.ocr import crnn


class CRNNReader:
    """Charge le CRNN figé et lit une plaque préparée : (codes, confiance minimale des caractères)."""

    def __init__(self, settings: Mapping[str, Any], project_root: str | Path) -> None:
        weights = Path(project_root) / str(settings["weights_path"])
        expected = settings.get("weights_sha256")
        self.settings = dict(settings)
        self.vocabulary = [str(code) for code in settings["vocabulary"]]
        self.rule = str(settings.get("rule", "agree"))
        if self.rule not in {"agree", "agree_or_primary"}:
            raise ValueError("second_reader.rule doit être agree ou agree_or_primary")
        self.models = []
        for path, digest in [(weights, expected), *[(Path(project_root) / str(m["path"]), m.get("sha256"))
                                                     for m in settings.get("ensemble", [])]]:
            if digest and hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Empreinte du CRNN inattendue : {path}")
            model = crnn.build(len(self.vocabulary), settings)
            model.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
            self.models.append(model.to(crnn.device()).eval())

    def read(self, prepared: np.ndarray) -> tuple[list[str], float]:
        if len(self.models) == 1:
            return crnn.read(self.models[0], [np.asarray(prepared)], self.vocabulary, self.settings)[0]
        if self.settings.get("ensemble_method") != "vote":
            raise ValueError("Un ensemble de CRNN exige second_reader.ensemble_method: vote")
        return crnn.read_ensemble(self.models, [np.asarray(prepared)], self.vocabulary, self.settings,
                                  int(self.settings.get("ensemble_min_votes", len(self.models) // 2 + 1)))[0]
