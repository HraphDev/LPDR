"""Nuqta-Arabic-OCR-0.8B (Apache-2.0) : modèle pré-entraîné, essayé comme troisième lecteur.

Le modèle n'impose jamais un texte : sa lecture ne sert qu'à départager le SVM et le CRNN.
Aucun entraînement. Réglages des auteurs : prompt officiel, réflexion désactivée, décodage glouton.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import cv2
import numpy as np

PROMPT = ("Transcribe the Arabic text in this image exactly as written. "
          "Include only the diacritics (tashkeel) that are visible in the image.")
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_IGNORED = re.compile(r"[\s|/\\\-_.:,;،ـ\u200e\u200f]+")


def letter_table(classes: Sequence[Mapping[str, Any]]) -> dict[str, str]:
    """Associe chaque lettre affichée ou alias d'un caractère à son code de classe."""
    table: dict[str, str] = {}
    for item in classes:
        code = str(item["code"])
        if code.isdigit():
            continue
        for text in [item["display"], *item.get("aliases", [])]:
            if len(str(text)) == 1:
                table[str(text)] = code
    return table


def plate_codes(text: str, letters: Mapping[str, str]) -> list[list[str]]:
    """Renvoie les lectures possibles chiffres-lettre-chiffres, dans les deux sens de lecture.

    Un caractère inconnu, une lettre absente ou en trop rend la lecture inutilisable (liste vide).
    """
    tokens = re.findall(r"[0-9]+|[^0-9\s]", _IGNORED.sub(" ", text.translate(_DIGITS)))
    if len(tokens) != 3 or not (tokens[0].isdigit() and tokens[2].isdigit()) or tokens[1] not in letters:
        return []
    first, letter, last = tokens[0], letters[tokens[1]], tokens[2]
    return [[*first, letter, *last], [*last, letter, *first]]


def tie_break(text: str, readings: Sequence[Sequence[str] | None], letters: Mapping[str, str]) -> list[str] | None:
    """Renvoie la lecture d'un de nos lecteurs confirmée exactement par Nuqta, sinon None."""
    possible = plate_codes(text, letters)
    for reading in readings:
        if reading and list(reading) in possible:
            return list(reading)
    return None


def _fields(codes: Sequence[str]) -> tuple[str, str, str] | None:
    """Sépare une lecture en (série, lettre, province)."""
    position = [index for index, code in enumerate(codes) if not code.isdigit()]
    if len(position) != 1 or position[0] in {0, len(codes) - 1}:
        return None
    cut = position[0]
    return "".join(codes[:cut]), codes[cut], "".join(codes[cut + 1:])


def confirm_by_field(text: str, svm: Sequence[str] | None, crnn: Sequence[str] | None,
                     letters: Mapping[str, str]) -> list[str] | None:
    """Garde la lecture complète du SVM ou du CRNN dont chaque partie est confirmée par un autre lecteur.

    Nuqta omet souvent la lettre et la province : il peut confirmer la série seule, le reste devant
    alors être commun au SVM et au CRNN. Si les deux lectures sont possibles, rien n'est choisi.
    """
    clean = _IGNORED.sub(" ", text.translate(_DIGITS))
    runs = re.findall(r"[0-9]+", clean)
    seen_letters = {letters[char] for char in re.findall(r"[^0-9\s]", clean) if char in letters}
    kept = []
    for own, other in ((svm, crnn), (crnn, svm)):
        fields = _fields(own) if own else None
        if fields is None:
            continue
        compared = (_fields(other) if other else None) or ("", "", "")
        serial, letter, province = fields
        remaining = list(runs)
        serial_seen = serial in remaining
        if serial_seen:
            remaining.remove(serial)
        confirmed = (serial_seen or serial == compared[0],
                     letter in seen_letters or letter == compared[1],
                     (serial_seen and province in remaining) or province == compared[2])
        if all(confirmed) and list(own) not in kept:
            kept.append(list(own))
    return kept[0] if len(kept) == 1 else None


class NuqtaReader:
    """Charge le modèle local et transcrit un recadrage de plaque."""

    def __init__(self, model_dir: str | Path, max_new_tokens: int = 48) -> None:
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor

        self.torch = torch
        self.max_new_tokens = max_new_tokens
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        self.processor = AutoProcessor.from_pretrained(model_dir, local_files_only=True)
        self.model = AutoModelForImageTextToText.from_pretrained(
            model_dir, dtype=torch.bfloat16, local_files_only=True).to(self.device).eval()

    def read(self, plate_crop: np.ndarray) -> str:
        """Transcrit le recadrage BGR tel quel."""
        from PIL import Image

        image = Image.fromarray(cv2.cvtColor(plate_crop, cv2.COLOR_BGR2RGB))
        messages = [{"role": "user", "content": [{"type": "image", "image": image}, {"type": "text", "text": PROMPT}]}]
        inputs = self.processor.apply_chat_template(
            messages, add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt",
            enable_thinking=False).to(self.device)
        with self.torch.no_grad():
            output = self.model.generate(**inputs, max_new_tokens=self.max_new_tokens, do_sample=False)
        return self.processor.decode(output[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
