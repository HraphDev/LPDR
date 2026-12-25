"""Evaluate a trained detector on the held-out test split only."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import mlflow
import yaml
from ultralytics import YOLO

from ml.detection.dataset_config import resolved_dataset_yaml

LOGGER = logging.getLogger("malpr.detection.evaluate")
REPO_ROOT = Path(__file__).resolve().parents[2]


def _read_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping."""
    with path.open(encoding="utf-8") as stream:
        content = yaml.safe_load(stream)
    if not isinstance(content, dict):
        raise TypeError(f"Configuration YAML invalide : {path}")
    return content


def _test_manifest(dataset: dict[str, Any]) -> Path:
    """Resolve and validate the test manifest without reading train or val data."""
    data_root = Path(dataset["path"])
    if not data_root.is_absolute():
        data_root = (REPO_ROOT / "ml/detection" / data_root).resolve()
    manifest = data_root / dataset["test"]
    if not manifest.is_file():
        raise FileNotFoundError(f"Manifeste test absent : {manifest}")
    if not any(line.strip() for line in manifest.read_text(encoding="utf-8").splitlines()):
        raise ValueError(f"Manifeste test vide : {manifest}")
    return manifest


def evaluate(weights: Path, config_path: Path, dataset_path: Path, output: Path) -> dict[str, Any]:
    """Measure detection metrics on the test split and log them to MLflow."""
    config = _read_yaml(config_path)
    dataset = _read_yaml(dataset_path)
    test_manifest = _test_manifest(dataset)
    if not weights.is_file():
        raise FileNotFoundError(f"Poids du détecteur absents : {weights}")

    tracking_uri = str(config["mlflow"]["tracking_uri"])
    if not tracking_uri.startswith(("http://", "https://", "file:", "sqlite:")):
        database_path = (REPO_ROOT / tracking_uri).resolve()
        database_path.parent.mkdir(parents=True, exist_ok=True)
        tracking_uri = f"sqlite:///{database_path.as_posix()}"
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(config["mlflow"]["experiment_name"])

    model = YOLO(str(weights))
    with resolved_dataset_yaml(dataset_path) as runtime_dataset:
        results = model.val(
            data=str(runtime_dataset),
            split="test",
            imgsz=int(config["imgsz"]),
            batch=int(config["batch"]),
            conf=float(config["prediction"]["conf"]),
            iou=float(config["prediction"]["iou"]),
            device=str(config["device"]),
            plots=True,
        )
    box_metrics = results.box
    metrics = {
        "map50": float(box_metrics.map50),
        "map50_95": float(box_metrics.map),
        "precision": float(box_metrics.mp),
        "recall": float(box_metrics.mr),
    }
    report = {
        "evaluated_at_utc": datetime.now(UTC).isoformat(),
        "split": "test",
        "test_manifest": str(test_manifest),
        "weights": str(weights.resolve()),
        "imgsz": int(config["imgsz"]),
        "preprocessing": config["preprocessing"]["method"],
        "metrics": metrics,
    }
    output = output if output.is_absolute() else (REPO_ROOT / output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    with mlflow.start_run(run_name=f"test-eval-{datetime.now(UTC):%Y%m%dT%H%M%SZ}"):
        mlflow.log_params(
            {
                "weights": str(weights.resolve()),
                "split": "test",
                "imgsz": int(config["imgsz"]),
                "conf": float(config["prediction"]["conf"]),
                "iou": float(config["prediction"]["iou"]),
                "preprocessing": config["preprocessing"]["method"],
            }
        )
        mlflow.log_metrics(metrics)
        mlflow.log_artifact(str(output), artifact_path="evaluation")
        mlflow.set_tag("split_test_used", "true")
    return report


def main() -> None:
    """Parse options and run the held-out test evaluation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "configs/detection.yaml")
    parser.add_argument("--dataset", type=Path, default=REPO_ROOT / "ml/detection/dataset.yaml")
    parser.add_argument("--output", type=Path, default=Path("models/detection/evaluation.json"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        print(json.dumps(evaluate(args.weights, args.config, args.dataset, args.output), indent=2))
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        LOGGER.error("%s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
