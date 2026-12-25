"""Train a HOG + RBF SVM using group cross-validation by plate."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Any

import joblib
import mlflow
import yaml
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.svm import SVC

from ml.recognition.dataset import load_character_dataset
from ml.recognition.features import HOGFeatureExtractor

LOGGER = logging.getLogger("malpr.recognition.train")
REPO_ROOT = Path(__file__).resolve().parents[2]


def _load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML mapping from disk."""
    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    if not isinstance(value, dict):
        raise TypeError(f"Configuration invalide : {path}")
    return value


def train_svm(
    manifest_path: Path,
    config_path: Path,
    output_path: Path,
) -> tuple[Path, dict[str, Any]]:
    """Fit a plate-grouped GridSearchCV on the train split only and save its best SVC."""
    config = _load_yaml(config_path)
    dataset = load_character_dataset(manifest_path, "train")
    groups = sorted(set(dataset.plate_ids))
    svm_config = config["svm"]
    folds = int(svm_config["cv_folds"])
    if len(groups) < folds:
        raise ValueError(f"Validation croisée impossible : {len(groups)} groupes pour {folds} plis")
    if len(set(dataset.labels)) < 2:
        raise ValueError("L'entraînement SVM nécessite au moins deux classes")

    extractor = HOGFeatureExtractor(config["features"])
    features = [extractor.extract(image) for image in dataset.images]
    experiment_config = config["mlflow"]
    tracking_uri = str(experiment_config["tracking_uri"])
    if not tracking_uri.startswith(("http://", "https://", "file:", "sqlite:")):
        database_path = (REPO_ROOT / tracking_uri).resolve()
        database_path.parent.mkdir(parents=True, exist_ok=True)
        tracking_uri = f"sqlite:///{database_path.as_posix()}"
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_config["experiment_name"])

    estimator = SVC(
        kernel=svm_config["kernel"],
        probability=bool(svm_config["probability"]),
        random_state=int(svm_config["random_state"]),
        class_weight=svm_config["class_weight"],
    )
    search = GridSearchCV(
        estimator=estimator,
        param_grid={"C": list(svm_config["c_grid"]), "gamma": list(svm_config["gamma_grid"])},
        cv=GroupKFold(n_splits=folds),
        scoring=svm_config["scoring"],
        n_jobs=int(svm_config["n_jobs"]),
        refit=True,
        return_train_score=True,
    )
    search.fit(features, dataset.labels, groups=dataset.plate_ids)

    output_path = output_path if output_path.is_absolute() else REPO_ROOT / output_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(search.best_estimator_, output_path)
    report: dict[str, Any] = {
        "split_used": "train",
        "plate_group_count": len(groups),
        "character_count": len(dataset.labels),
        "classes": sorted(set(dataset.labels)),
        "best_parameters": search.best_params_,
        "cv_scoring": svm_config["scoring"],
        "group_cv_score": float(search.best_score_),
        "weights_path": str(output_path.resolve()),
    }
    with mlflow.start_run(run_name="hog-svm-group-cv"):
        mlflow.log_params(
            {
                "kernel": svm_config["kernel"],
                "probability": bool(svm_config["probability"]),
                "cv_folds": folds,
                "scoring": svm_config["scoring"],
                "feature_size": "x".join(str(value) for value in extractor.image_size),
                "feature_extractor": "HOG",
                "training_split": "train",
                "class_weight": svm_config["class_weight"],
                "plate_group_count": len(groups),
                "character_count": len(dataset.labels),
            }
        )
        mlflow.log_params({f"best_{key}": value for key, value in search.best_params_.items()})
        mlflow.log_metric("group_cv_score", float(search.best_score_))
        mlflow.log_artifact(str(output_path), artifact_path="model")
    return output_path, report


def main() -> None:
    """Train the SVM from a local character manifest."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=REPO_ROOT / "data/processed/characters/manifest.csv")
    parser.add_argument("--config", type=Path, default=REPO_ROOT / "configs/recognition.yaml")
    parser.add_argument("--output", type=Path, default=Path("models/recognition/svm.joblib"))
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        output_path, report = train_svm(args.manifest, args.config, args.output)
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        LOGGER.error("%s", exc)
        raise SystemExit(1) from exc
    print(f"Modèle sauvegardé : {output_path}")
    print(yaml.safe_dump(report, allow_unicode=True, sort_keys=False))


if __name__ == "__main__":
    main()
