"""Régression du calcul de précision sélective du notebook de reconnaissance."""

import ast
import json
from pathlib import Path
from types import SimpleNamespace

import nbformat
import numpy as np
import yaml
from sklearn.metrics import confusion_matrix


def test_threshold_precision_counts_wrong_segmentation_as_error(tmp_path: Path) -> None:
    """Une lecture de sept caractères acceptée pour une vérité de huit est un échec."""
    notebook = nbformat.read("notebooks/04_recognition_experiments.ipynb", as_version=4)
    tree = ast.parse(notebook.cells[6].source)
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef)
                    and node.name == "evaluate_manual_validation")
    model = SimpleNamespace(classes_=np.array(["1"]), predict_proba=lambda matrix: np.ones((len(matrix), 1)))
    config = yaml.safe_load(Path("configs/recognition.yaml").read_text())
    namespace = {
        "np": np, "json": json, "yaml": yaml, "config": config,
        "joblib": SimpleNamespace(load=lambda path: model),
        "cv2": SimpleNamespace(IMREAD_COLOR=1, imread=lambda *args: np.ones((30, 90), dtype=np.uint8)),
        "CharSegmenter": lambda settings: SimpleNamespace(segment=lambda image: [object() for _ in range(7)]),
        "HOGFeatureExtractor": lambda settings: SimpleNamespace(extract=lambda char: np.ones(3)),
        "PlateValidator": lambda *args, **kwargs: SimpleNamespace(validate=lambda *values: SimpleNamespace(is_valid=True)),
        "rectify_plate": lambda image, **kwargs: image,
        "enhance_plate": lambda image, **kwargs: image,
        "confusion_matrix": confusion_matrix,
        "FORMAT_CONFIG": Path("configs/plate_formats.yaml"),
        "CLASS_MAPPING": Path("configs/character_classes.yaml"),
        "CONDITION_REVIEW": tmp_path / "conditions.csv",
        "PROCESSED_CHARACTERS": tmp_path,
        "VALIDATION_REPORT_PATH": tmp_path / "metrics.json",
        "TARGET_EXACT_MATCH_PRECISION": 0.95,
        "MIN_VALIDATION_PLATES_FOR_CALIBRATION": 1,
        "MIN_ACCEPTED_PLATES": 1,
        "read_csv_rows": lambda path: [],
        "plate_rows": [{"plate_id": "synthetic", "split": "val", "image_path": "synthetic.jpg"}],
        "transcription_rows": [{"plate_id": "synthetic", "split": "val", "annotation_status": "transcription validée",
                                "transcription": "1|1|1|1|1|1|1|1"}],
    }
    module = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))
    # Fonction locale du notebook du dépôt, extraite pour tester le vrai calcul.
    exec(compile(module, "notebook04:calibration", "exec"), namespace)  # noqa: S102
    metrics = namespace["evaluate_manual_validation"](tmp_path / "model.joblib")
    first_threshold = metrics["threshold_sweep"][0]
    assert metrics["segmentation_exact_plates"] == 0
    assert first_threshold["accepted_plates"] == 1
    assert first_threshold["precision"] == 0.0
    assert first_threshold["coverage"] == 1.0
    assert not metrics["threshold_calibrated"]
