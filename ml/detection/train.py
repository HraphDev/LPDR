"""Train YOLO11 on the training and validation splits and log the run to MLflow."""

from __future__ import annotations

import argparse
import csv
import logging
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import mlflow
import torch
import yaml
from ultralytics import YOLO

from ml.detection.dataset_config import resolved_dataset_yaml

LOGGER = logging.getLogger("malpr.detection.train")
REPO_ROOT = Path(__file__).resolve().parents[2]


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping from disk."""
    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    if not isinstance(value, dict):
        raise TypeError(f"La configuration doit être un objet YAML : {path}")
    return value


def _require_training_data(dataset: dict[str, Any]) -> None:
    """Fail early if the training or validation manifests are missing."""
    data_root = Path(dataset["path"])
    if not data_root.is_absolute():
        data_root = (REPO_ROOT / "ml/detection" / data_root).resolve()
    for split in ("train", "val"):
        manifest = data_root / dataset[split]
        if not manifest.is_file():
            raise FileNotFoundError(f"Manifeste {split} absent : {manifest}")
        entries = [line.strip() for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
        if not entries:
            raise ValueError(f"Manifeste {split} vide : {manifest}")


def _last_epoch_metrics(results_csv: Path) -> dict[str, float]:
    """Read scalar metrics from the last completed training epoch."""
    if not results_csv.is_file():
        return {}
    with results_csv.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        return {}
    metrics: dict[str, float] = {}
    for name, raw_value in rows[-1].items():
        if raw_value is None:
            continue
        try:
            metrics[name.strip()] = float(raw_value.strip())
        except (TypeError, ValueError):
            continue
    return metrics


def train(config_path: Path, dataset_path: Path) -> Path:
    """Run transfer learning and return the run output directory."""
    config = load_yaml(config_path)
    dataset = load_yaml(dataset_path)
    _require_training_data(dataset)

    device = str(config.get("device", "mps"))
    if device == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError(
            "PyTorch MPS n'est pas disponible dans cet environnement. "
            "Vérifie la version de macOS et l'installation PyTorch Apple Silicon."
        )

    run_name = datetime.now(UTC).strftime("yolo11n-%Y%m%dT%H%M%SZ")
    output_root = REPO_ROOT / "models/detection/runs"
    tracking_uri = str(config["mlflow"]["tracking_uri"])
    if not tracking_uri.startswith(("http://", "https://", "file:", "sqlite:")):
        database_path = (REPO_ROOT / tracking_uri).resolve()
        database_path.parent.mkdir(parents=True, exist_ok=True)
        tracking_uri = f"sqlite:///{database_path.as_posix()}"
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(config["mlflow"]["experiment_name"])

    parameters = {
        "model": config["model"],
        "device": device,
        "imgsz": int(config["imgsz"]),
        "epochs": int(config["epochs"]),
        "batch": int(config["batch"]),
        "workers": int(config["workers"]),
        "seed": int(config["seed"]),
        "deterministic": bool(config["deterministic"]),
        "preprocessing": config["preprocessing"]["method"],
        "dataset_yaml": str(dataset_path.resolve()),
    }

    with mlflow.start_run(run_name=run_name) as active_run:
        mlflow.log_params(parameters)
        model = YOLO(config["model"])
        try:
            with resolved_dataset_yaml(dataset_path) as runtime_dataset:
                model.train(
                    data=str(runtime_dataset),
                    imgsz=parameters["imgsz"],
                    epochs=parameters["epochs"],
                    batch=parameters["batch"],
                    workers=parameters["workers"],
                    seed=parameters["seed"],
                    deterministic=parameters["deterministic"],
                    device=device,
                    project=str(output_root),
                    name=run_name,
                    exist_ok=False,
                    plots=True,
                    save=True,
                )
        except RuntimeError as exc:
            if device == "mps" and any(
                token in str(exc).lower() for token in ("out of memory", "memory allocation", "alloc failed")
            ):
                raise RuntimeError(
                    "Échec d'allocation sur MPS. Réduis batch (ex. 2), puis imgsz (ex. 512) "
                    "dans configs/detection.yaml et relance avec un nouvel identifiant de run."
                ) from exc
            raise

        run_dir = output_root / run_name
        results_csv = run_dir / "results.csv"
        best_weights = run_dir / "weights/best.pt"
        if not best_weights.is_file():
            raise RuntimeError(f"Le meilleur poids n'a pas été produit : {best_weights}")
        stable_weights = REPO_ROOT / "models/detection/best.pt"
        stable_weights.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(best_weights, stable_weights)
        metrics = _last_epoch_metrics(results_csv)
        if metrics:
            mlflow.log_metrics(metrics)
        for artifact in (best_weights, stable_weights, run_dir / "weights/last.pt", results_csv, run_dir / "args.yaml"):
            if artifact.is_file():
                mlflow.log_artifact(str(artifact), artifact_path="training")
        mlflow.set_tag("split_test_used", "false")
        mlflow.set_tag("mlflow_run_id", active_run.info.run_id)

    LOGGER.info("Entraînement terminé : %s", run_dir)
    return run_dir


def main() -> None:
    """Parse command line options and launch training."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "configs/detection.yaml")
    parser.add_argument("--dataset", type=Path, default=REPO_ROOT / "ml/detection/dataset.yaml")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        train(args.config, args.dataset)
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        LOGGER.error("%s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
