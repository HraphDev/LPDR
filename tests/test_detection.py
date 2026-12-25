"""Unit tests for the YOLO plate detector adapter."""

import importlib
import sys
import types
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml

from ml.detection.dataset_config import resolved_dataset_yaml

fake_ultralytics = types.ModuleType("ultralytics")
fake_ultralytics.YOLO = object
with patch.dict(sys.modules, {"ultralytics": fake_ultralytics}):
    detector_module = importlib.import_module("src.pipeline.detector")
PlateDetector = detector_module.PlateDetector
Detection = detector_module.Detection


class FakeScalar:
    """Minimal tensor-like confidence value."""

    def __init__(self, value: float) -> None:
        self.value = value

    def item(self) -> float:
        return self.value


class FakeCoordinates:
    """Minimal tensor-like coordinate row."""

    def __init__(self, values: list[float]) -> None:
        self.values = values

    def tolist(self) -> list[float]:
        return self.values


class FakeBoxes:
    """Small collection exposing the Ultralytics box attributes."""

    def __init__(self, coordinates: list[list[float]], scores: list[float]) -> None:
        self.xyxy = [FakeCoordinates(row) for row in coordinates]
        self.conf = [FakeScalar(score) for score in scores]

    def __len__(self) -> int:
        return len(self.conf)


class FakeModel:
    """Mock model returning a prebuilt result sequence."""

    def __init__(self, results: list[object]) -> None:
        self.results = results
        self.kwargs: dict[str, object] = {}

    def predict(self, **kwargs: object) -> list[object]:
        self.kwargs = kwargs
        return self.results


def make_detector(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, results: list[object]) -> PlateDetector:
    """Construct a detector with a mocked YOLO implementation."""
    weights = tmp_path / "weights.pt"
    weights.write_bytes(b"mock weights")
    monkeypatch.setattr(detector_module, "YOLO", lambda _path: None)
    detector = PlateDetector(str(weights), conf=0.3, imgsz=640)
    detector.model = FakeModel(results)
    return detector


def test_detect_returns_empty_list_when_no_plate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Return an empty list for a prediction result without boxes."""
    detector = make_detector(tmp_path, monkeypatch, [types.SimpleNamespace(boxes=FakeBoxes([], []))])

    assert detector.detect(object()) == []


def test_detect_returns_pixel_boxes_sorted_by_confidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Convert box coordinates to integer pixels and sort descending by score."""
    boxes = FakeBoxes([[10.2, 20.7, 50.4, 70.1], [1, 2, 3, 4]], [0.6, 0.95])
    detector = make_detector(tmp_path, monkeypatch, [types.SimpleNamespace(boxes=boxes)])

    detections = detector.detect(object())

    assert detections == [
        Detection(bbox=(1, 2, 3, 4), confidence=0.95),
        Detection(bbox=(10, 21, 50, 70), confidence=0.6),
    ]


def test_dataset_yaml_resolves_project_relative_manifests(tmp_path: Path) -> None:
    """Materialize split paths from the repository YAML without editing it."""
    yaml_path = tmp_path / "ml/detection/dataset.yaml"
    yaml_path.parent.mkdir(parents=True)
    yaml_path.write_text(
        "path: ../../data\ntrain: splits/train.txt\nval: splits/val.txt\ntest: splits/test.txt\nnames:\n  0: license_plate\n",
        encoding="utf-8",
    )
    data_root = tmp_path / "data"
    image = data_root / "annotated/images/example.jpg"
    image.parent.mkdir(parents=True)
    image.write_bytes(b"example")
    manifest = data_root / "splits/train.txt"
    manifest.parent.mkdir(parents=True)
    manifest.write_text("annotated/images/example.jpg\n", encoding="utf-8")

    with resolved_dataset_yaml(yaml_path) as runtime_path:
        runtime = yaml.safe_load(runtime_path.read_text(encoding="utf-8"))
        runtime_manifest = Path(runtime["train"])
        runtime_image = Path(runtime_manifest.read_text(encoding="utf-8").strip())

        assert runtime_image == image.resolve()
        assert runtime_image.is_file()
        assert runtime["path"] == str(data_root.resolve())

    assert "../../data" in yaml_path.read_text(encoding="utf-8")

