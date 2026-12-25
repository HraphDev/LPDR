"""Draw YOLO plate detections on example images for visual inspection."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml
from ultralytics import YOLO

REPO_ROOT = Path(__file__).resolve().parents[2]


def _read_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping."""
    with path.open(encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    if not isinstance(config, dict):
        raise TypeError(f"Configuration YAML invalide : {path}")
    return config


def predict(
    source: Path,
    weights: Path,
    config_path: Path,
    output_dir: Path,
) -> Path:
    """Run inference on one image or a directory and save annotated images."""
    if not source.exists():
        raise FileNotFoundError(f"Source d'images absente : {source}")
    if not weights.is_file():
        raise FileNotFoundError(f"Poids du détecteur absents : {weights}")
    config = _read_yaml(config_path)
    output_dir = output_dir if output_dir.is_absolute() else REPO_ROOT / output_dir
    run_name = datetime.now(UTC).strftime("examples-%Y%m%dT%H%M%SZ")
    model = YOLO(str(weights))
    model.predict(
        source=str(source),
        imgsz=int(config["imgsz"]),
        conf=float(config["prediction"]["conf"]),
        iou=float(config["prediction"]["iou"]),
        device=str(config["device"]),
        project=str(output_dir),
        name=run_name,
        exist_ok=False,
        save=True,
        save_txt=True,
        verbose=False,
    )
    return output_dir / run_name


def main() -> None:
    """Parse CLI options and save prediction examples."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Image ou dossier d'images à inspecter")
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "configs/detection.yaml")
    parser.add_argument("--output-dir", type=Path, default=Path("models/detection/predictions"))
    args = parser.parse_args()
    output = predict(args.source, args.weights, args.config, args.output_dir)
    print(f"Prédictions sauvegardées dans : {output}")


if __name__ == "__main__":
    main()
