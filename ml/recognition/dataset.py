"""Load character crops from a plate-grouped manifest."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

ALLOWED_SPLITS = {"train", "val", "test"}
REQUIRED_COLUMNS = {"plate_id", "split", "image_path", "label"}


@dataclass(frozen=True)
class CharacterDataset:
    """Images, labels and plate groups for a single dataset split."""

    images: tuple[np.ndarray, ...]
    labels: tuple[str, ...]
    plate_ids: tuple[str, ...]
    split: str


def load_character_dataset(manifest_path: Path, split: str) -> CharacterDataset:
    """Read character crops for one split and reject plate-level leakage.

    The manifest columns are ``plate_id,split,image_path,label``. Image paths
    are relative to the manifest directory and may not escape that directory.
    All rows are checked for plate-level split consistency, but image files are
    opened only for the requested split.
    """
    manifest_path = Path(manifest_path).resolve()
    if split not in ALLOWED_SPLITS:
        raise ValueError(f"split doit être parmi {sorted(ALLOWED_SPLITS)}")
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifeste de caractères absent : {manifest_path}")

    with manifest_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None or not REQUIRED_COLUMNS.issubset(reader.fieldnames):
            missing = REQUIRED_COLUMNS - set(reader.fieldnames or ())
            raise ValueError(f"Colonnes manquantes dans le manifeste : {sorted(missing)}")
        rows = list(reader)

    plate_splits: dict[str, str] = {}
    for row_number, row in enumerate(rows, start=2):
        plate_id = (row.get("plate_id") or "").strip()
        row_split = (row.get("split") or "").strip()
        label = (row.get("label") or "").strip()
        image_path = (row.get("image_path") or "").strip()
        if not plate_id or not label or not image_path:
            raise ValueError(f"Champs vides à la ligne {row_number}")
        if row_split not in ALLOWED_SPLITS:
            raise ValueError(f"Split invalide à la ligne {row_number} : {row_split}")
        previous_split = plate_splits.setdefault(plate_id, row_split)
        if previous_split != row_split:
            raise ValueError(f"Fuite de plaque {plate_id!r} entre {previous_split} et {row_split}")

    images: list[np.ndarray] = []
    labels: list[str] = []
    plate_ids: list[str] = []
    root = manifest_path.parent
    for row in rows:
        if row["split"].strip() != split:
            continue
        image_path = (root / row["image_path"].strip()).resolve()
        if not image_path.is_relative_to(root):
            raise ValueError(f"Chemin image hors du répertoire du manifeste : {row['image_path']}")
        image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
        if image is None:
            raise ValueError(f"Crop illisible ou absent : {image_path}")
        images.append(image)
        labels.append(row["label"].strip())
        plate_ids.append(row["plate_id"].strip())
    return CharacterDataset(tuple(images), tuple(labels), tuple(plate_ids), split)
