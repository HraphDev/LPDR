"""Troisième lecteur Nuqta (décision de l'utilisateur du 2026-12-22) : départage SVM et CRNN, jamais seul.

Consulté seulement pour une plaque refusée. La lecture gardée est toujours celle, complète, du SVM ou du CRNN,
et chacune de ses parties (série, lettre, province) doit être confirmée par un deuxième lecteur (notebook 195).
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path
from threading import Lock
from typing import Any

import numpy as np
import yaml

from ml.ocr.nuqta import NuqtaReader, confirm_by_field, letter_table


class NuqtaTieBreaker:
    """Vérifie les poids au démarrage et charge le modèle à la première plaque à départager."""

    def __init__(self, settings: Mapping[str, Any], project_root: str | Path) -> None:
        root = Path(project_root)
        if settings.get("rule") != "confirm_by_field":
            raise ValueError("third_reader.rule doit être confirm_by_field")
        self.model_dir = root / str(settings["model_dir"])
        weights = self.model_dir / "model.safetensors"
        if not weights.is_file():
            raise FileNotFoundError(f"Poids du troisième lecteur absents : {weights}")
        with weights.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != settings["weights_sha256"]:
                raise ValueError(f"Empreinte du troisième lecteur inattendue : {weights}")
        classes = yaml.safe_load((root / "configs/character_classes.yaml").read_text(encoding="utf-8"))["classes"]
        self.letters = letter_table(classes)
        self.max_new_tokens = int(settings["max_new_tokens"])
        self._reader: NuqtaReader | None = None
        self._lock = Lock()

    def read(self, plate_crop: np.ndarray) -> str:
        """Transcrit le recadrage, en chargeant le modèle au premier appel."""
        with self._lock:
            if self._reader is None:
                self._reader = NuqtaReader(self.model_dir, self.max_new_tokens)
            return self._reader.read(plate_crop)

    def confirm(self, text: str, svm: Sequence[str] | None, crnn: Sequence[str] | None) -> list[str] | None:
        """Renvoie la lecture du SVM ou du CRNN confirmée partie par partie, sinon None."""
        return confirm_by_field(text, svm, crnn, self.letters)
