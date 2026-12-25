"""Evaluate character classification and plate segmentation on the test split."""

from __future__ import annotations

import argparse
import csv
import json
import logging
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import cv2
import joblib
import mlflow
import yaml
from sklearn.metrics import accuracy_score, confusion_matrix

from ml.preprocessing.enhancement import enhance_plate
from ml.preprocessing.rectification import rectify_plate
from ml.recognition.dataset import load_character_dataset
from ml.recognition.features import HOGFeatureExtractor
from src.pipeline.char_segmenter import CharSegmenter

LOGGER = logging.getLogger("malpr.recognition.evaluate")
REPO_ROOT = Path(__file__).resolve().parents[2]


def classification_metrics(
    y_true: list[str], y_pred: list[str], plate_ids: list[str]
) -> dict[str, Any]:
    """Calculate character accuracy, exact match and a labeled confusion matrix."""
    if not y_true or len(y_true) != len(y_pred) or len(y_true) != len(plate_ids):
        raise ValueError("Les prédictions, étiquettes et groupes doivent être non vides et alignés")
    classes = sorted(set(y_true) | set(y_pred))
    correct_by_plate: dict[str, bool] = {}
    for truth, prediction, plate_id in zip(y_true, y_pred, plate_ids, strict=True):
        correct_by_plate[plate_id] = correct_by_plate.get(plate_id, True) and truth == prediction
    return {
        "character_accuracy": float(accuracy_score(y_true, y_pred)),
        "exact_match_accuracy": sum(correct_by_plate.values()) / len(correct_by_plate),
        "confusion_matrix_labels": classes,
        "confusion_matrix": confusion_matrix(y_true, y_pred, labels=classes).tolist(),
        "plate_count": len(correct_by_plate),
        "character_count": len(y_true),
    }


def _test_plate_crops(
    manifest_path: Path,
    expected_counts: Counter[str],
    config: dict[str, Any],
    segmenter: CharSegmenter,
) -> tuple[int, int]:
    """Measure exact segment counts for test plate crops only."""
    manifest_path = manifest_path.resolve()
    with manifest_path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"plate_id", "split", "image_path"}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError(f"Le manifeste plaques doit contenir : {sorted(required)}")
        rows = list(reader)

    split_by_plate: dict[str, str] = {}
    for row in rows:
        plate_id, split = row["plate_id"].strip(), row["split"].strip()
        if not plate_id or split not in {"train", "val", "test"}:
            raise ValueError("plate_id ou split invalide dans le manifeste plaques")
        previous = split_by_plate.setdefault(plate_id, split)
        if previous != split:
            raise ValueError(f"Fuite de plaque {plate_id!r} entre {previous} et {split}")

    root = manifest_path.parent
    test_plate_ids = {row["plate_id"].strip() for row in rows if row["split"].strip() == "test"}
    expected_plate_ids = set(expected_counts)
    if test_plate_ids != expected_plate_ids:
        missing = sorted(expected_plate_ids - test_plate_ids)
        extra = sorted(test_plate_ids - expected_plate_ids)
        raise ValueError(f"Manifestes test incohérents; crops manquants={missing}, plaques sans labels={extra}")

    correct = total = 0
    rectification = config["rectification"]
    enhancement = config["enhancement"]
    for row in rows:
        plate_id = row["plate_id"].strip()
        if row["split"].strip() != "test" or plate_id not in expected_counts:
            continue
        image_path = (root / row["image_path"].strip()).resolve()
        if not image_path.is_relative_to(root):
            raise ValueError(f"Crop hors du répertoire du manifeste : {row['image_path']}")
        image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Crop de plaque illisible : {image_path}")
        image = rectify_plate(image, **rectification)
        image = enhance_plate(image, **enhancement)
        actual_count = len(segmenter.segment(image))
        correct += actual_count == expected_counts[plate_id]
        total += 1
    if total == 0:
        raise ValueError("Aucun crop test commun aux manifestes caractères et plaques")
    return correct, total


def evaluate_svm(
    model_path: Path,
    character_manifest: Path,
    plate_manifest: Path,
    config_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    """Evaluate a frozen estimator on test crops and test plate images only."""
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if not model_path.is_file():
        raise FileNotFoundError(f"Modèle SVM absent : {model_path}")
    test_data = load_character_dataset(character_manifest, "test")
    if not test_data.labels:
        raise ValueError("Aucun crop de caractère dans le split test")
    model = joblib.load(model_path)
    extractor = HOGFeatureExtractor(config["features"])
    features = [extractor.extract(image) for image in test_data.images]
    predicted = model.predict(features).tolist()
    metrics = classification_metrics(list(test_data.labels), predicted, list(test_data.plate_ids))

    expected_counts = Counter(test_data.plate_ids)
    segmenter = CharSegmenter(config["segmentation"])
    segmented_correct, segmented_total = _test_plate_crops(
        plate_manifest, expected_counts, config, segmenter
    )
    metrics["exact_segmentation_rate"] = segmented_correct / segmented_total
    metrics["segmented_plate_count"] = segmented_total
    report: dict[str, Any] = {
        "evaluated_at_utc": datetime.now(UTC).isoformat(),
        "split": "test",
        "model_path": str(model_path.resolve()),
        "character_manifest": str(character_manifest.resolve()),
        "plate_manifest": str(plate_manifest.resolve()),
        "metrics": metrics,
    }
    output_path = output_path if output_path.is_absolute() else REPO_ROOT / output_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    tracking = config["mlflow"]
    tracking_uri = str(tracking["tracking_uri"])
    if not tracking_uri.startswith(("http://", "https://", "file:", "sqlite:")):
        database_path = (REPO_ROOT / tracking_uri).resolve()
        database_path.parent.mkdir(parents=True, exist_ok=True)
        tracking_uri = f"sqlite:///{database_path.as_posix()}"
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(tracking["experiment_name"])
    with mlflow.start_run(run_name="test-evaluation"):
        mlflow.log_params({"split": "test", "feature_extractor": "HOG", "classifier": "SVC-RBF"})
        mlflow.log_metrics(
            {
                "character_accuracy": metrics["character_accuracy"],
                "exact_match_accuracy": metrics["exact_match_accuracy"],
                "exact_segmentation_rate": metrics["exact_segmentation_rate"],
            }
        )
        mlflow.log_artifact(str(output_path), artifact_path="evaluation")
    return report


def main() -> None:
    """Run final evaluation on the test split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path("models/recognition/svm.joblib"))
    parser.add_argument("--characters", type=Path, default=Path("data/processed/characters/manifest.csv"))
    parser.add_argument("--plates", type=Path, default=Path("data/processed/characters/plates.csv"))
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "configs/recognition.yaml")
    parser.add_argument("--output", type=Path, default=Path("models/recognition/evaluation.json"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        print(json.dumps(evaluate_svm(args.model, args.characters, args.plates, args.config, args.output), indent=2))
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        LOGGER.error("%s", exc)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
