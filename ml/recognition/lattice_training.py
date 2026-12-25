"""Training helpers for the candidate-lattice HOG + SVM recognizer (train split only).

Functions are module-level so that joblib workers import them by reference and read the
feature cache through memory mapping instead of receiving a copy of it.
"""

from __future__ import annotations

import hashlib
import math
from collections import Counter
from collections.abc import Mapping, Sequence
from functools import lru_cache
from pathlib import Path
from typing import Any

import cv2
import joblib
import numpy as np
from sklearn.svm import SVC

from ml.recognition.features import CandidateFeatureExtractor
from src.core.types import CharImage
from src.pipeline.candidate_segmenter import CandidateSegmenter
from src.pipeline.lattice_decoder import LatticeDecoder

Box = Sequence[int]


def iou(first: Box, second: Box) -> float:
    """Intersection over union of two (x1, y1, x2, y2) boxes."""
    overlap_x = max(0, min(first[2], second[2]) - max(first[0], second[0]))
    overlap_y = max(0, min(first[3], second[3]) - max(first[1], second[1]))
    intersection = overlap_x * overlap_y
    union = ((first[2] - first[0]) * (first[3] - first[1]) + (second[2] - second[0]) * (second[3] - second[1])
             - intersection)
    return intersection / union if union else 0.0


def describe_plate(project_root: Path, plate: Mapping[str, Any], config: Mapping[str, Any]) -> dict[str, Any]:
    """Propose candidates and compute descriptors for one verified prepared plate."""
    image = cv2.imread(str(project_root / plate["prepared_path"]))
    if image is None or hashlib.sha256(image.tobytes()).hexdigest() != plate["prepared_sha256"]:
        raise ValueError(f"Pixels préparés modifiés : {plate['plate_id']}")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    height = gray.shape[0]
    segmenter = CandidateSegmenter(config["segmentation"]["candidates"])
    extractor = CandidateFeatureExtractor(config["features"])
    candidates = segmenter.propose(gray)
    boxes = [candidate.bbox for candidate in candidates]
    features = np.asarray([extractor.extract_candidate(c, height) for c in candidates], dtype=np.float32)
    truth = np.asarray([extractor.extract_candidate(CharImage(gray[y1:y2, x1:x2], (x1, y1, x2, y2), 0), height)
                        for x1, y1, x2, y2 in plate["boxes"]], dtype=np.float32)
    overlaps = np.asarray([[iou(box, reference) for reference in plate["boxes"]] for box in boxes], dtype=np.float32)
    return {"boxes": boxes, "features": features.reshape(len(boxes), truth.shape[1]),
            "truth": truth, "overlaps": overlaps.reshape(len(boxes), len(plate["boxes"])), "height": height}


@lru_cache(maxsize=2)
def load_cache(path: str) -> dict[str, Any]:
    """Load the per-plate descriptor cache, memory-mapped in worker processes."""
    return joblib.load(path, mmap_mode="r")


def structural_negatives(boxes: Sequence[Box], truth_boxes: Sequence[Box], overlaps: np.ndarray,
                         settings: Mapping[str, Any]) -> np.ndarray:
    """Candidates that look like characters but are not one, all labelled `reject`.

    * thin and tall strokes lying outside every reference box (field separators, frame
      edges, screws read as `1`);
    * merged candidates that contain at least two reference characters (missing digits).
    The rule only uses the reference rectangles of the same train plate.
    """
    if not len(boxes) or not len(truth_boxes):
        return np.zeros(0, dtype=int)
    candidate = np.asarray(boxes, dtype=float)
    truth = np.asarray(truth_boxes, dtype=float)
    truth_width = float(np.median(truth[:, 2] - truth[:, 0]))
    truth_height = float(np.median(truth[:, 3] - truth[:, 1]))
    width = candidate[:, 2] - candidate[:, 0]
    height = candidate[:, 3] - candidate[:, 1]
    ix = np.clip(np.minimum(candidate[:, None, 2], truth[None, :, 2]) - np.maximum(candidate[:, None, 0], truth[None, :, 0]), 0, None)
    iy = np.clip(np.minimum(candidate[:, None, 3], truth[None, :, 3]) - np.maximum(candidate[:, None, 1], truth[None, :, 1]), 0, None)
    intersection = ix * iy
    inside_candidate = intersection.max(axis=1) / np.maximum(width * height, 1.0)
    truth_area = (truth[:, 2] - truth[:, 0]) * (truth[:, 3] - truth[:, 1])
    covered = (intersection / np.maximum(truth_area[None, :], 1.0)) >= float(settings["merged_min_coverage"])
    best = np.asarray(overlaps, dtype=float).reshape(len(boxes), len(truth_boxes)).max(axis=1)
    thin = ((height >= float(settings["thin_min_height_ratio"]) * truth_height)
            & (width <= float(settings["thin_max_width_ratio"]) * truth_width)
            & (inside_candidate < float(settings["thin_max_inside_ratio"])))
    merged = covered.sum(axis=1) >= 2
    return np.flatnonzero((thin | merged) & (best < 0.5))


def training_samples(described: Mapping[str, Any], plates: Sequence[Mapping[str, Any]], training: Mapping[str, Any],
                     seed: int) -> tuple[np.ndarray, np.ndarray, dict[str, np.ndarray]]:
    """Reference boxes, near-duplicate positives and random `reject` negatives."""
    rng = np.random.default_rng(seed)
    features: list[np.ndarray] = []
    labels: list[str] = []
    negatives: dict[str, np.ndarray] = {}
    for plate in plates:
        data = described[plate["plate_id"]]
        features.extend(np.asarray(data["truth"]))
        labels.extend(plate["codes"])
        if not len(data["boxes"]):
            negatives[plate["plate_id"]] = np.zeros(0, dtype=int)
            continue
        overlaps = np.asarray(data["overlaps"])
        best, owner = overlaps.max(axis=1), overlaps.argmax(axis=1)
        for index in np.flatnonzero(best >= training["positive_iou"]):
            features.append(np.asarray(data["features"][index]))
            labels.append(plate["codes"][owner[index]])
        negative = np.flatnonzero(best < training["negative_max_iou"])
        negatives[plate["plate_id"]] = negative
        chosen = rng.choice(negative, size=min(len(negative), int(training["random_negatives_per_plate"])), replace=False)
        settings = training.get("structural_negatives")
        if settings:
            structural = np.setdiff1d(structural_negatives(data["boxes"], plate["boxes"], overlaps, settings), chosen)
            cap = int(settings["per_plate"])
            if len(structural) > cap:
                structural = rng.choice(structural, size=cap, replace=False)
            chosen = np.r_[chosen, structural].astype(int)
        features.extend(np.asarray(data["features"][chosen]))
        labels.extend(["reject"] * len(chosen))
    return np.asarray(features, dtype=np.float32), np.asarray(labels), negatives


def fit_lattice_svm(described: Mapping[str, Any], plates: Sequence[Mapping[str, Any]], training: Mapping[str, Any],
                    seed: int, c_value: float, gamma: float | str) -> tuple[SVC, dict[str, Any]]:
    """Fit with random negatives, mine hard negatives on the same train plates, then refit."""
    features, labels, negatives = training_samples(described, plates, training, seed)
    parameters = {"kernel": "rbf", "C": c_value, "gamma": gamma, "class_weight": "balanced",
                  "random_state": int(training["random_state"])}
    first = SVC(probability=True, **parameters).fit(features, labels)
    rng = np.random.default_rng(seed + 1)
    mined = rng.choice(len(plates), size=min(len(plates), int(training["hard_negative_plates"])), replace=False)
    reject = list(first.classes_).index("reject")
    hard: list[np.ndarray] = []
    for index in mined:
        plate = plates[int(index)]
        negative = negatives[plate["plate_id"]]
        if not len(negative):
            continue
        candidate_features = np.asarray(described[plate["plate_id"]]["features"][negative])
        probability = first.predict_proba(candidate_features)[:, reject]
        order = np.argsort(probability)[:int(training["hard_negatives_per_plate"])]
        hard.extend(candidate_features[order[probability[order] < float(training["hard_negative_max_reject_probability"])]])
    features = np.vstack([features, np.asarray(hard, dtype=np.float32).reshape(-1, features.shape[1])])
    labels = np.r_[labels, ["reject"] * len(hard)]
    model = SVC(probability=True, **parameters).fit(features, labels)
    return model, {"samples": len(labels), "hard_negatives": len(hard), "classes": dict(Counter(labels.tolist()))}


def read_plate(model: Any, decoder: LatticeDecoder, data: Mapping[str, Any]) -> dict[str, Any] | None:
    """Full lattice reading of one described plate."""
    if not len(data["boxes"]):
        return None
    path = decoder.decode(data["boxes"], model.predict_proba(np.asarray(data["features"])), model.classes_, data["height"])
    if path is None:
        return None
    return {"labels": path.labels, "confidence": float(min(path.probabilities)),
            "boxes": [list(map(int, data["boxes"][index])) for index in path.indices]}


def run_fold(cache_path: str, plates: Sequence[Mapping[str, Any]], fold: int, train_index: Sequence[int],
             held_index: Sequence[int], config: Mapping[str, Any], c_value: float,
             gamma: float | str) -> tuple[int, dict[str, Any], list[str], dict[str, np.ndarray]]:
    """Train on `train_index` plates; return candidate probabilities for the held-out group fold."""
    described = load_cache(cache_path)
    training = config["lattice_training"]
    model, info = fit_lattice_svm(described, [plates[i] for i in train_index], training,
                                  int(training["random_state"]) + fold, c_value, gamma)
    probabilities = {}
    for index in held_index:
        data = described[plates[index]["plate_id"]]
        probabilities[plates[index]["plate_id"]] = (model.predict_proba(np.asarray(data["features"])) if len(data["boxes"])
                                                    else np.zeros((0, len(model.classes_))))
    return fold, info, [str(code) for code in model.classes_], probabilities


def path_confidence(decoder: LatticeDecoder, mode: str, boxes: Sequence[Box], probabilities: np.ndarray,
                    classes: Sequence[str], path: Any) -> float:
    """Confidence of a decoded path; see `recognition.confidence` in the YAML configuration."""
    classes = [str(code) for code in classes]
    chosen = np.asarray(path.probabilities, dtype=float)
    if mode == "min_probability":
        return float(chosen.min())
    if mode == "min_probability_and_unexplained":
        return float(min(chosen.min(), 1 - decoder.unexplained_character_probability(boxes, probabilities, classes, path)))
    if mode == "min_character_odds":
        reject = np.asarray(probabilities, dtype=float)[path.indices, classes.index("reject")]
        return float((chosen / (chosen + reject + 1e-9)).min())
    raise ValueError(f"Mode de confiance inconnu : {mode}")


def wilson_lower_bound(successes: int, total: int, z: float = 1.959964) -> float:
    """Lower end of the Wilson score interval for a binomial proportion."""
    if not total:
        return 0.0
    proportion = successes / total
    centre = proportion + z * z / (2 * total)
    margin = z * math.sqrt(proportion * (1 - proportion) / total + z * z / (4 * total * total))
    return (centre - margin) / (1 + z * z / total)
