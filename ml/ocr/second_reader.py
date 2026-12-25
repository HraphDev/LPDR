"""EasyOCR comme second lecteur, à côté du SVM HOG (décision d'équipe du 2026-12-21).

EasyOCR ne remplace pas le lecteur principal : sa lecture sert à vérifier, par accord, la lecture du treillis.
Deux usages sont mesurés :

- ``plate`` : lecture de toute la plaque, puis remise en ordre mécanique des champs (EasyOCR rend une plaque
  marocaine dans l'ordre de droite à gauche des champs) ;
- ``fields`` : relecture des seules régions trouvées par le lecteur principal (chiffres à gauche de la lettre,
  lettre, chiffres à droite), avec une liste de caractères permise par région.

Aucune lettre n'est déduite du format : un caractère illisible ou hors classes rend la lecture inutilisable.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

ARABIC_INDIC = {chr(0x0660 + i): str(i) for i in range(10)} | {chr(0x06F0 + i): str(i) for i in range(10)}
# Alef sans hamza : n'est pas une lettre de plaque ; EasyOCR lit ainsi les séparateurs verticaux.
SEPARATOR_LIKE = {"ا", "|", "l", "I"}


def display_to_code(classes: Sequence[Mapping[str, Any]]) -> dict[str, str]:
    """Table caractère affiché ou alias → code de classe (configs/character_classes.yaml)."""
    table: dict[str, str] = {}
    for item in classes:
        for token in [item["display"], *item.get("aliases", [])]:
            if len(str(token)) == 1:
                table[str(token)] = str(item["code"])
    return table


def tokens(text: str, table: Mapping[str, str]) -> list[str] | None:
    """Codes d'un fragment ; None si un caractère n'appartient à aucune classe."""
    out = []
    for char in unicodedata.normalize("NFC", text):
        char = ARABIC_INDIC.get(char, char)
        if char.isspace() or char in SEPARATOR_LIKE:
            continue
        if char not in table:
            return None
        out.append(table[char])
    return out


def plate_codes(fragments: Sequence[tuple[float, str]], table: Mapping[str, str]) -> list[str] | None:
    """Lecture de plaque entière : fragments triés de gauche à droite ; dans un fragment qui contient une
    lettre arabe, l'ordre des suites (chiffres / lettres) est inversé, celui des chiffres d'une suite gardé."""
    codes: list[str] = []
    for _, text in sorted(fragments, key=lambda item: item[0]):
        parts = tokens(text, table)
        if parts is None:
            return None
        runs: list[list[str]] = []
        for code in parts:
            if runs and runs[-1][0].isdigit() == code.isdigit():
                runs[-1].append(code)
            else:
                runs.append([code])
        if any(not run[0].isdigit() for run in runs) and any(unicodedata.bidirectional(c) in {"AL", "R"} for c in text):
            runs.reverse()
        codes.extend(code for run in runs for code in run)
    return codes or None


def field_regions(boxes: Sequence[Sequence[int]], labels: Sequence[str], width: int, height: int,
                  margin_ratio: float = 0.15) -> list[tuple[str, tuple[int, int, int, int]]] | None:
    """Régions (type, x0, x1, y0, y1) autour de la lettre lue par le lecteur principal : série, lettre, province."""
    letters = [i for i, code in enumerate(labels) if not code.isdigit()]
    if len(letters) != 1:
        return None
    k = letters[0]
    margin = int(round(margin_ratio * height))
    y0 = max(0, min(b[1] for b in boxes) - margin)
    y1 = min(height, max(b[3] for b in boxes) + margin)
    regions = []
    if k > 0:
        regions.append(("digits", (0, min(width, boxes[k - 1][2] + margin), y0, y1)))
    regions.append(("letter", (max(0, boxes[k][0] - margin), min(width, boxes[k][2] + margin), y0, y1)))
    if k < len(boxes) - 1:
        regions.append(("digits", (max(0, boxes[k + 1][0] - margin), width, y0, y1)))
    return regions


class EasyOCRSecondReader:
    """Lecteur EasyOCR local (modèles dans `models/easyocr`, téléchargement désactivé)."""

    def __init__(self, project_root: str | Path, classes: Sequence[Mapping[str, Any]], gpu: bool = False) -> None:
        import easyocr

        storage = Path(project_root) / "models/easyocr"
        self.reader = easyocr.Reader(["ar", "en"], gpu=gpu, model_storage_directory=str(storage),
                                     user_network_directory=str(storage / "user"), verbose=False, download_enabled=False)
        self.table = display_to_code(classes)
        letters = sorted(char for char, code in self.table.items() if not code.isdigit() and not char.isascii())
        latin = sorted(char for char, code in self.table.items() if not code.isdigit() and char.isascii() and char.isupper())
        self.digit_allowlist = "0123456789"
        self.letter_allowlist = "".join(letters + latin)

    def read_plate(self, image: np.ndarray) -> tuple[list[str] | None, float]:
        results = self.reader.readtext(image, detail=1, paragraph=False,
                                       allowlist=self.digit_allowlist + self.letter_allowlist)
        if not results:
            return None, 0.0
        fragments = [(float(min(point[0] for point in box)), text) for box, text, _ in results]
        return plate_codes(fragments, self.table), float(min(conf for _, _, conf in results))

    def read_fields(self, gray: np.ndarray, boxes: Sequence[Sequence[int]], labels: Sequence[str]) -> tuple[list[str] | None, float]:
        regions = field_regions(boxes, labels, gray.shape[1], gray.shape[0])
        if regions is None:
            return None, 0.0
        codes: list[str] = []
        confidence = 1.0
        for kind, region in regions:
            allow = self.digit_allowlist if kind == "digits" else self.letter_allowlist
            results = self.reader.recognize(gray, horizontal_list=[list(region)], free_list=[], allowlist=allow, detail=1)
            if not results:
                return None, 0.0
            parts = tokens("".join(text for _, text, _ in results), self.table)
            if not parts or (kind == "letter" and len(parts) != 1):
                return None, 0.0
            codes.extend(parts)
            confidence = min(confidence, *(float(conf) for _, _, conf in results))
        return codes, confidence
