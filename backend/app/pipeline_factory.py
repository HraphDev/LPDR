"""Construction du moteur d'inférence à partir des artefacts locaux."""

from pathlib import Path
from typing import Any

import joblib
import yaml

from backend.app.core.config import load_backend_config
from src.pipeline.alpr_pipeline import ALPRPipeline

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read_yaml(path: Path) -> dict[str, Any]:
    """Lit un fichier YAML dont la racine doit être une table."""

    with path.open(encoding="utf-8") as stream:
        value = yaml.safe_load(stream)
    if not isinstance(value, dict):
        raise TypeError(f"Configuration YAML invalide : {path}")
    return value


def build_pipeline() -> ALPRPipeline:
    """Charge une fois les poids YOLO/SVM et compose le pipeline d'inférence."""

    backend_config = load_backend_config()
    paths = {
        key: PROJECT_ROOT / value
        for key, value in backend_config.inference.model_dump().items()
    }
    missing = [str(path) for path in paths.values() if not path.is_file()]
    if missing:
        raise FileNotFoundError("Artefacts ou règles d'inférence absents : " + ", ".join(missing))

    detection_config = _read_yaml(PROJECT_ROOT / "configs/detection.yaml")
    recognition_config = _read_yaml(PROJECT_ROOT / "configs/recognition.yaml")

    from ml.recognition.features import CandidateFeatureExtractor, HOGFeatureExtractor
    from src.pipeline.char_segmenter import CharSegmenter
    from src.pipeline.detector import PlateDetector
    from src.pipeline.svm_recognizer import SVMRecognizer
    from src.pipeline.validator import PlateValidator

    lattice = recognition_config["recognition"].get("decoding", "segments") == "lattice"
    lattice_components: dict[str, Any] = {}
    if lattice:
        from src.pipeline.candidate_segmenter import CandidateSegmenter
        from src.pipeline.lattice_decoder import LatticeDecoder

        lattice_components = {
            "candidate_segmenter": CandidateSegmenter(recognition_config["segmentation"]["candidates"]),
            "lattice_decoder": LatticeDecoder(_read_yaml(paths["plate_formats"])["formats"], recognition_config["lattice"]),
        }
        if recognition_config.get("box_scorer", {}).get("enabled", False):
            from src.pipeline.box_scorer import BoxScorer

            lattice_components["box_scorer"] = BoxScorer(recognition_config["box_scorer"], PROJECT_ROOT)
        if recognition_config.get("second_reader", {}).get("enabled", False):
            from src.pipeline.crnn_reader import CRNNReader

            lattice_components["second_reader"] = CRNNReader(recognition_config["second_reader"], PROJECT_ROOT)
        if recognition_config.get("third_reader", {}).get("enabled", False):
            from src.pipeline.nuqta_reader import NuqtaTieBreaker

            lattice_components["third_reader"] = NuqtaTieBreaker(recognition_config["third_reader"], PROJECT_ROOT)
    extractor_class = CandidateFeatureExtractor if lattice else HOGFeatureExtractor
    recognizer = SVMRecognizer(
        segmenter=CharSegmenter(recognition_config["segmentation"]),
        extractor=extractor_class(recognition_config["features"]),
        svm=joblib.load(paths["recognizer_weights"]),
        validator=PlateValidator(
            paths["plate_formats"],
            paths["character_classes"],
            invalid_format_status=recognition_config["recognition"]["invalid_format_status"],
        ),
        config_path=PROJECT_ROOT / "configs/recognition.yaml",
        **lattice_components,
    )
    detector_config = detection_config["prediction"]
    detector = PlateDetector(
        weights_path=str(paths["detector_weights"]),
        conf=float(detector_config["conf"]),
        imgsz=int(detection_config["preprocessing"]["imgsz"]),
        min_aspect_ratio=float(detector_config.get("min_aspect_ratio", 0)),
    )
    return ALPRPipeline(
        detector=detector, recognizer=recognizer, close_up=detection_config.get("close_up")
    )
