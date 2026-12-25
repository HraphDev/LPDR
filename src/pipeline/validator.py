"""Validate a character sequence against explicitly approved plate rules."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from src.core.types import CharImage, Status, ValidationResult


class PlateValidator:
    """Apply only format rules marked as validated in a YAML file."""

    def __init__(
        self,
        formats_path: str | Path,
        class_mapping_path: str | Path,
        invalid_format_status: str = Status.NOT_RECOGNIZED,
    ) -> None:
        """Load approved format rules and label display mappings."""
        if invalid_format_status not in {Status.NOT_RECOGNIZED, Status.LOW_CONFIDENCE}:
            raise ValueError("invalid_format_status doit être not_recognized ou low_confidence")
        self.invalid_format_status = invalid_format_status
        self.formats_path = Path(formats_path)
        self.class_mapping_path = Path(class_mapping_path)
        self.formats = self._load_yaml(self.formats_path).get("formats", [])
        classes = self._load_yaml(self.class_mapping_path).get("classes", [])
        self.display_map = {str(entry["code"]): str(entry["display"]) for entry in classes}
        self._validate_rules()

    @staticmethod
    def _load_yaml(path: Path) -> dict[str, Any]:
        """Load a YAML mapping, rejecting missing or malformed configuration."""
        if not path.is_file():
            raise FileNotFoundError(f"Configuration de validation absente : {path}")
        with path.open(encoding="utf-8") as stream:
            content = yaml.safe_load(stream)
        if not isinstance(content, dict):
            raise TypeError(f"Configuration YAML invalide : {path}")
        return content

    def _validate_rules(self) -> None:
        """Check the structure of candidate rules without asserting their truth."""
        for rule in self.formats:
            if not {"name", "pattern", "line_count", "output_order", "validated"}.issubset(rule):
                raise ValueError("Chaque format doit définir name, pattern, line_count, output_order, validated")
            if int(rule["line_count"]) < 1:
                raise ValueError("line_count doit être positif")
            if rule["output_order"] not in {"spatial", "reverse"}:
                raise ValueError("output_order doit être spatial ou reverse")
            re.compile(str(rule["pattern"]))
            structure = rule.get("structure")
            if structure:
                for name in ("serial_length_range", "province_length_range"):
                    values = structure[name]
                    if len(values) != 2 or not 1 <= int(values[0]) <= int(values[1]):
                        raise ValueError(f"Structure de format invalide : {name}")
                for name in ("digit_codes", "letter_codes"):
                    if not structure[name] or any(str(code) not in self.display_map for code in structure[name]):
                        raise ValueError(f"Classes de format invalides : {name}")

    def validate(self, segments: list[CharImage], labels: list[str]) -> ValidationResult:
        """Return a validated display string or a non-recognition decision."""
        if not segments or len(segments) != len(labels):
            return ValidationResult(False, "", "segmentation vide ou étiquettes désalignées", Status.NOT_RECOGNIZED)
        spatial_text = "".join(str(label) for label in labels)
        line_count = len({segment.line_index for segment in segments})
        matches = [
            rule
            for rule in self.formats
            if rule["validated"] is True
            and int(rule["line_count"]) == line_count
            and re.fullmatch(str(rule["pattern"]), spatial_text) is not None
        ]
        if len(matches) != 1:
            reason = "aucun format validé correspondant" if not matches else "plusieurs formats validés correspondent"
            return ValidationResult(False, "", reason, self.invalid_format_status)

        rule = matches[0]
        ordered_labels = labels if rule["output_order"] == "spatial" else list(reversed(labels))
        missing = [label for label in ordered_labels if str(label) not in self.display_map]
        if missing:
            return ValidationResult(False, "", f"codes sans glyphe d'affichage : {sorted(set(missing))}", self.invalid_format_status)
        text = "".join(self.display_map[str(label)] for label in ordered_labels)
        return ValidationResult(True, text, str(rule["name"]), Status.COMPLETED)

    def validate_codes(self, codes: list[str]) -> ValidationResult:
        """Validate a single-line reading made of class codes, without segmented characters."""
        return self.validate([CharImage(None, (0, 0, 0, 0), 0) for _ in codes], list(codes))

    def decode(self, segments: list[CharImage], probabilities: np.ndarray, classes: list[str]) -> list[str]:
        """Choisir les classes les plus probables dans la structure approuvée, sans renormaliser."""
        probabilities = np.asarray(probabilities, dtype=float)
        if (probabilities.shape != (len(segments), len(classes))
                or not np.isfinite(probabilities).all()
                or np.any(probabilities < 0) or np.any(probabilities > 1)
                or len(set(classes)) != len(classes)):
            raise ValueError("Probabilités ou classes invalides pour le décodage")
        if not segments:
            return []
        index_by_class = {str(code): index for index, code in enumerate(classes)}
        candidates = []
        for rule in self.formats:
            structure = rule.get("structure")
            if rule.get("validated") is not True or not structure:
                continue
            minimum, maximum = map(int, structure["serial_length_range"])
            province_minimum, province_maximum = map(int, structure["province_length_range"])
            for serial_length in range(minimum, maximum + 1):
                province_length = len(segments) - serial_length - 1
                if not province_minimum <= province_length <= province_maximum:
                    continue
                allowed = ([structure["digit_codes"]] * serial_length
                           + [structure["letter_codes"]]
                           + [structure["digit_codes"]] * province_length)
                selected = []
                for position, codes in enumerate(allowed):
                    available = [index_by_class[str(code)] for code in codes if str(code) in index_by_class]
                    if not available:
                        break
                    selected.append(max(available, key=lambda index: probabilities[position, index]))
                if len(selected) != len(segments):
                    continue
                values = probabilities[np.arange(len(segments)), selected]
                labels = [str(classes[index]) for index in selected]
                if np.any(values <= 0) or not self.validate(segments, labels).is_valid:
                    continue
                candidates.append((float(np.log(values).sum()), labels))
        return max(candidates, key=lambda candidate: candidate[0])[1] if candidates else []
