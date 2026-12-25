"""Unit tests for phase 3 recognition components."""

from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import cv2
import joblib
import numpy as np
import pytest
import yaml

from ml.preprocessing.enhancement import enhance_plate
from ml.preprocessing.rectification import rectify_plate, rectify_with_transform
from ml.recognition.dataset import load_character_dataset
from ml.recognition.evaluate import _test_plate_crops, classification_metrics
from ml.recognition.features import HOGFeatureExtractor
from ml.recognition.train_svm import train_svm
from src.core.types import CharImage, RecognitionResult, Status, ValidationResult
from src.pipeline.char_segmenter import CharSegmenter
from src.pipeline.plate_extractor import extract_plate
from src.pipeline.svm_recognizer import SVMRecognizer
from src.pipeline.validator import PlateValidator

# Ces tests couvrent le décodage par segments ; l’application utilise le treillis v1 (configs/recognition.yaml).
SEGMENTS_CONFIG = Path("configs/recognition_segments_previous.yaml")
RECOGNITION_CONFIG = yaml.safe_load(SEGMENTS_CONFIG.read_text(encoding="utf-8"))
SEGMENTER = CharSegmenter(RECOGNITION_CONFIG["segmentation"])
FEATURE_EXTRACTOR = HOGFeatureExtractor(RECOGNITION_CONFIG["features"])


def test_format_decoding_does_not_inflate_character_confidence(tmp_path: Path) -> None:
    config = yaml.safe_load(Path("configs/recognition_segments_previous.yaml").read_text())
    config["recognition"].update(min_character_confidence=0.5, format_aware_decoding=True)
    path = tmp_path / "recognition.yaml"
    path.write_text(yaml.safe_dump(config))
    chars = [CharImage(np.zeros((10, 5), np.uint8), (i * 10, 0, i * 10 + 5, 10), 0) for i in range(4)]
    probabilities = np.array([[0.9, 0, 0, 0, 0.1], [0, 0.4, 0, 0, 0.6],
                              [0, 0, 0.1, 0.9, 0], [0, 0, 0.9, 0, 0.1]])
    model = SimpleNamespace(classes_=np.array(["1", "2", "3", "a", "h"]), predict_proba=lambda _: probabilities)
    recognizer = SVMRecognizer(
        SimpleNamespace(segment=lambda _: chars), lambda _: np.zeros(2), model,
        PlateValidator("configs/plate_formats.yaml", "configs/character_classes.yaml"), config_path=path,
    )
    result = recognizer.recognize(np.full((30, 100), 255, np.uint8))
    assert result.status == Status.LOW_CONFIDENCE
    assert result.confidence == pytest.approx(0.4)
    assert result.text == ""


def test_format_decoding_refuses_zero_probability_structure() -> None:
    validator = PlateValidator("configs/plate_formats.yaml", "configs/character_classes.yaml")
    chars = [CharImage(np.zeros((10, 5), np.uint8), (i * 10, 0, i * 10 + 5, 10), 0) for i in range(4)]
    assert validator.decode(chars, np.array([[1.0, 0.0]] * 4), ["1", "a"]) == []


@pytest.mark.parametrize("angle", [0.0, 20.0, -20.0])
def test_baseline_grouping_isolates_a_skewed_text_row(angle: float) -> None:
    settings = yaml.safe_load(Path("configs/recognition_recovery.yaml").read_text())["line_grouping"]
    image = np.full((200, 500), 255, np.uint8)
    cv2.putText(image, "234567", (140, 125), cv2.FONT_HERSHEY_SIMPLEX, 1.3, 0, 2)
    cv2.circle(image, (30, 25), 5, 0, -1)
    matrix = cv2.getRotationMatrix2D((250, 100), angle, 1.0)
    image = cv2.warpAffine(image, matrix, (500, 200), borderValue=255)
    segmenter = CharSegmenter({**RECOGNITION_CONFIG["segmentation"], "line_grouping": settings})
    chars = segmenter.segment(image)
    assert len(chars) == 6
    assert all(c.bbox[0] > 50 for c in chars)
    assert [c.bbox[0] for c in chars] == sorted(c.bbox[0] for c in chars)


def test_rectification_returns_coordinate_transform_for_annotations() -> None:
    image = np.zeros((200, 360, 3), np.uint8)
    corners = np.array([[30, 90], [290, 30], [310, 100], [50, 160]], np.int32)
    cv2.fillConvexPoly(image, corners, (255, 255, 255))
    params = yaml.safe_load(Path("configs/recognition_recovery.yaml").read_text())["refinement"]
    warped, matrix = rectify_with_transform(image, **params)
    points = corners.astype(np.float32).reshape(1, 4, 2)
    projected = cv2.perspectiveTransform(points, matrix)
    restored = cv2.perspectiveTransform(projected, np.linalg.inv(matrix))
    assert warped.shape[0] < image.shape[0]
    assert np.allclose(points, restored, atol=0.001)
    assert projected.min() >= -3
    assert projected[..., 0].max() <= warped.shape[1] + 3
    assert projected[..., 1].max() <= warped.shape[0] + 3


def test_open_parallel_edges_can_be_deskewed_without_a_quad() -> None:
    image = np.full((200, 360), 255, np.uint8)
    cv2.line(image, (30, 60), (320, 140), 0, 2)
    cv2.line(image, (30, 80), (320, 160), 0, 2)
    recovery = yaml.safe_load(Path("configs/recognition_recovery.yaml").read_text())
    params = {**recovery["refinement"], "min_contour_area_ratio": 1.0, "deskew": recovery["deskew"]}
    result, matrix = rectify_with_transform(image, **params)
    points = np.float32([[[30, 60], [320, 140]]])
    mapped = cv2.perspectiveTransform(points, matrix)[0]
    assert abs(mapped[0, 1] - mapped[1, 1]) < 3
    assert not np.allclose(matrix, np.eye(3))
    assert result.size > 0


def test_refinement_keeps_character_boxes_in_original_coordinates() -> None:
    plate = np.full((70, 280), 255, np.uint8)
    cv2.putText(plate, "234567", (30, 52), cv2.FONT_HERSHEY_SIMPLEX, 1.3, 0, 2)
    source = np.float32([[0, 0], [279, 0], [279, 69], [0, 69]])
    destination = np.float32([[30, 90], [310, 30], [330, 100], [50, 160]])
    image = cv2.warpPerspective(plate, cv2.getPerspectiveTransform(source, destination), (360, 200))
    params = yaml.safe_load(Path("configs/recognition_recovery.yaml").read_text())["refinement"]
    segmenter = CharSegmenter({**RECOGNITION_CONFIG["segmentation"], "refinement": params})
    chars = segmenter.segment(image)
    assert len(chars) == 6
    assert all(0 <= x1 < x2 <= 360 and 0 <= y1 < y2 <= 200 for x1, y1, x2, y2 in [c.bbox for c in chars])
    assert all(c.image.size for c in chars)


def test_projection_search_finds_small_text_band_inside_tall_crop() -> None:
    projection = yaml.safe_load(Path("configs/recognition_recovery.yaml").read_text())["projection"]
    segmenter = CharSegmenter({**RECOGNITION_CONFIG["segmentation"], "projection": projection})
    plate = np.full((180, 480), 255, np.uint8)
    cv2.putText(plate, "234567", (90, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.3, 0, 2)
    result = segmenter.segment(plate)
    assert len(result) == 6
    assert all(70 <= char.bbox[1] < char.bbox[3] <= 115 for char in result)
    assert [char.bbox[0] for char in result] == sorted(char.bbox[0] for char in result)


def test_projection_does_not_invent_text_on_uniform_crop() -> None:
    projection = yaml.safe_load(Path("configs/recognition_recovery.yaml").read_text())["projection"]
    segmenter = CharSegmenter({**RECOGNITION_CONFIG["segmentation"], "projection": projection})
    assert segmenter.segment(np.full((100, 300), 80, np.uint8)) == []


def test_detached_marks_include_hamza_without_merging_neighbor() -> None:
    config = {**RECOGNITION_CONFIG["segmentation"], "detached_marks": {
        "enabled": True, "max_mark_height_ratio": 0.18,
        "max_vertical_gap_ratio": 0.18, "min_horizontal_overlap": 0.5,
    }}
    segmenter = CharSegmenter(config)
    mask = np.zeros((100, 220), np.uint8)
    cv2.rectangle(mask, (60, 30), (70, 85), 255, -1)
    cv2.rectangle(mask, (57, 15), (74, 21), 255, -1)
    cv2.rectangle(mask, (140, 30), (160, 85), 255, -1)
    # Bruit hors de l'alignement horizontal : ne pas rattacher au voisin.
    cv2.rectangle(mask, (110, 15), (115, 20), 255, -1)
    assert segmenter._merge_detached_marks(mask, [(60, 30, 71, 86), (140, 30, 161, 86)]) == [
        (57, 15, 75, 86), (140, 30, 161, 86),
    ]


@pytest.mark.parametrize("number", ["12", "123", "1234", "12345"])
def test_team_approved_serial_lengths(number: str) -> None:
    validator = PlateValidator("configs/plate_formats.yaml", "configs/character_classes.yaml")
    labels = [*number, "a", "4", "9"]
    segments = [CharImage(np.zeros((10, 5), np.uint8), (i * 7, 0, i * 7 + 5, 10), 0) for i in range(len(labels))]
    assert validator.validate(segments, labels).is_valid


@pytest.mark.parametrize("number", ["1", "123456"])
def test_unapproved_serial_lengths_stay_rejected(number: str) -> None:
    validator = PlateValidator("configs/plate_formats.yaml", "configs/character_classes.yaml")
    labels = [*number, "a", "4", "9"]
    segments = [CharImage(np.zeros((10, 5), np.uint8), (i * 7, 0, i * 7 + 5, 10), 0) for i in range(len(labels))]
    assert not validator.validate(segments, labels).is_valid


@pytest.mark.parametrize("height,width,ratio,expected", [(200, 600, 0.5, 101), (40, 120, 0.5, 31), (200, 40, 0.5, 39), (200, 600, 0.0, 31)])
def test_adaptive_window_scales_with_height_and_stays_inside_image(
    monkeypatch: pytest.MonkeyPatch, height: int, width: int, ratio: float, expected: int,
) -> None:
    """La fenêtre suit la résolution sans dépasser le plus petit côté."""
    segmenter = CharSegmenter({**RECOGNITION_CONFIG["segmentation"], "adaptive_block_height_ratio": ratio})
    original = cv2.adaptiveThreshold
    observed = []

    def threshold(image, maximum, method, polarity, block_size, constant):
        observed.append(block_size)
        return original(image, maximum, method, polarity, block_size, constant)

    monkeypatch.setattr(cv2, "adaptiveThreshold", threshold)
    assert segmenter.segment(np.full((height, width), 255, np.uint8)) == []
    assert observed == [expected, expected]


@pytest.mark.parametrize("ratio", [-0.1, 1.1, float("nan")])
def test_segmenter_rejects_invalid_adaptive_height_ratio(ratio: float) -> None:
    with pytest.raises(ValueError, match="adaptive_block_height_ratio"):
        CharSegmenter({**RECOGNITION_CONFIG["segmentation"], "adaptive_block_height_ratio": ratio})


def test_rectification_falls_back_to_original_when_no_quad_is_found() -> None:
    """Return an unmodified crop when no suitable contour is present."""
    image = np.zeros((80, 120, 3), dtype=np.uint8)
    params = RECOGNITION_CONFIG["rectification"]

    result = rectify_plate(image, **params)

    assert result.shape == image.shape
    assert np.array_equal(result, image)
    assert result is not image


def test_rectification_corrects_a_synthetic_perspective_quad() -> None:
    """Warp a large synthetic skewed plate contour to a near-rectangular crop."""
    image = np.zeros((120, 180, 3), dtype=np.uint8)
    corners = np.array([[25, 35], [150, 15], [160, 75], [35, 95]], dtype=np.int32)
    cv2.fillConvexPoly(image, corners, (255, 255, 255))
    params = RECOGNITION_CONFIG["rectification"]

    result = rectify_plate(image, **params)

    assert result.shape[0] < image.shape[0]
    assert result.shape[1] < image.shape[1]
    assert abs(result.shape[1] / result.shape[0] - 2.0) < 0.5


def test_enhancement_preserves_shape_dtype_and_input() -> None:
    """Enhancement keeps image dimensions and does not mutate its argument."""
    image = np.full((48, 96, 3), 110, dtype=np.uint8)
    image[15:33, 15:80] = 125
    original = image.copy()
    config = RECOGNITION_CONFIG["enhancement"]

    result = enhance_plate(image, clahe=config["clahe"], denoise=config["denoise"])

    assert result.shape == image.shape
    assert result.dtype == image.dtype
    assert np.array_equal(image, original)


def test_enhancement_can_be_disabled() -> None:
    """Disabled operations return a separate, identical image copy."""
    image = np.arange(64, dtype=np.uint8).reshape(8, 8)

    result = enhance_plate(image, clahe={"enabled": False}, denoise={"enabled": False})

    assert np.array_equal(result, image)
    assert result is not image


def test_segmenter_returns_empty_list_for_blank_plate() -> None:
    """A blank plate crop yields no guessed character segments."""
    plate = np.full((60, 180), 255, dtype=np.uint8)

    assert SEGMENTER.segment(plate) == []


def test_segmenter_finds_characters_in_single_line_order() -> None:
    """Separate synthetic glyph components from left to right."""
    plate = np.full((60, 180), 255, dtype=np.uint8)
    for x in (25, 60, 95, 130):
        cv2.rectangle(plate, (x, 15), (x + 12, 45), 0, thickness=-1)

    chars = SEGMENTER.segment(plate)

    assert len(chars) == 4
    assert [char.bbox[0] for char in chars] == [25, 60, 95, 130]
    assert {char.line_index for char in chars} == {0}


def test_segmenter_keeps_skewed_wide_plate_on_one_line() -> None:
    """A wide plate remains one row when glyph centers drift vertically."""
    plate = np.full((60, 180), 255, dtype=np.uint8)
    for x, y in zip((20, 55, 90, 125), (8, 14, 20, 26), strict=True):
        cv2.rectangle(plate, (x, y), (x + 12, y + 30), 0, thickness=-1)

    chars = SEGMENTER.segment(plate)

    assert len(chars) == 4
    assert {char.line_index for char in chars} == {0}


def test_segmenter_groups_two_rows_top_to_bottom() -> None:
    """Assign a two-line synthetic plate to separate ordered rows."""
    plate = np.full((90, 160), 255, dtype=np.uint8)
    for x in (25, 60, 95):
        cv2.rectangle(plate, (x, 10), (x + 12, 34), 0, thickness=-1)
        cv2.rectangle(plate, (x, 55), (x + 12, 79), 0, thickness=-1)

    chars = SEGMENTER.segment(plate)

    assert len(chars) == 6
    assert [char.line_index for char in chars] == [0, 0, 0, 1, 1, 1]


def test_hog_extractor_returns_fixed_finite_descriptor() -> None:
    """HOG uses the configured fixed grid for segmented characters."""
    character = np.zeros((25, 13), dtype=np.uint8)
    cv2.line(character, (3, 2), (9, 22), 255, thickness=2)

    descriptor = FEATURE_EXTRACTOR.extract(character)

    assert descriptor.shape == (324,)
    assert descriptor.dtype == np.float32
    assert np.isfinite(descriptor).all()


def test_hog_extractor_accepts_char_image_contract() -> None:
    """The extractor accepts the segmenter output wrapper."""
    from src.core.types import CharImage

    character = CharImage(image=np.ones((20, 10), dtype=np.uint8), bbox=(1, 2, 11, 22), line_index=0)

    assert FEATURE_EXTRACTOR(character).ndim == 1


def test_character_dataset_loads_only_requested_split_by_plate(tmp_path: Path) -> None:
    """Load crops and labels while preserving plate IDs and split boundaries."""
    crops = tmp_path / "crops"
    crops.mkdir()
    cv2.imwrite(str(crops / "train.png"), np.ones((16, 8), dtype=np.uint8))
    cv2.imwrite(str(crops / "test.png"), np.zeros((16, 8), dtype=np.uint8))
    manifest = tmp_path / "manifest.csv"
    manifest.write_text(
        "plate_id,split,image_path,label\nplate-a,train,crops/train.png,7\nplate-b,test,crops/test.png,ب\n",
        encoding="utf-8",
    )

    dataset = load_character_dataset(manifest, "train")

    assert dataset.split == "train"
    assert dataset.labels == ("7",)
    assert dataset.plate_ids == ("plate-a",)
    assert len(dataset.images) == 1


def test_character_dataset_rejects_plate_split_leakage(tmp_path: Path) -> None:
    """Reject a plate that appears in more than one split."""
    manifest = tmp_path / "manifest.csv"
    manifest.write_text(
        "plate_id,split,image_path,label\nplate-a,train,a.png,7\nplate-a,test,b.png,8\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Fuite de plaque"):
        load_character_dataset(manifest, "train")


def test_svm_training_uses_group_cv_and_saves_estimator(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Train on synthetic characters and save a model using plate-grouped CV."""
    manifest_dir = tmp_path / "dataset"
    manifest_dir.mkdir()
    rows = ["plate_id,split,image_path,label"]
    for index in range(6):
        plate_id = f"plate-{index}"
        for character_index, label in enumerate(("0", "1")):
            image = np.zeros((24, 16), dtype=np.uint8)
            if label == "0":
                cv2.rectangle(image, (4, 4), (11, 20), 255, thickness=2)
            else:
                cv2.line(image, (8, 3), (8, 21), 255, thickness=2)
            name = f"{plate_id}-{character_index}.png"
            cv2.imwrite(str(manifest_dir / name), image)
            rows.append(f"{plate_id},train,{name},{label}")
    manifest = manifest_dir / "manifest.csv"
    manifest.write_text("\n".join(rows) + "\n", encoding="utf-8")
    config = yaml.safe_load(Path("configs/recognition_segments_previous.yaml").read_text(encoding="utf-8"))
    config["svm"].update({"c_grid": [1.0], "gamma_grid": ["scale"], "cv_folds": 3, "n_jobs": 1})
    config_path = tmp_path / "recognition.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")

    class FakeRun:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

    monkeypatch.setattr("ml.recognition.train_svm.mlflow.set_tracking_uri", lambda *_args: None)
    monkeypatch.setattr("ml.recognition.train_svm.mlflow.set_experiment", lambda *_args: None)
    monkeypatch.setattr("ml.recognition.train_svm.mlflow.start_run", lambda **_kwargs: FakeRun())
    monkeypatch.setattr("ml.recognition.train_svm.mlflow.log_params", lambda *_args: None)
    monkeypatch.setattr("ml.recognition.train_svm.mlflow.log_metric", lambda *_args: None)
    monkeypatch.setattr("ml.recognition.train_svm.mlflow.log_artifact", lambda *_args, **_kwargs: None)

    output, report = train_svm(manifest, config_path, tmp_path / "model.joblib")
    model = joblib.load(output)

    assert output.is_file()
    assert report["split_used"] == "train"
    assert report["plate_group_count"] == 6
    assert report["cv_scoring"] == "balanced_accuracy"
    assert 0.0 <= report["group_cv_score"] <= 1.0
    assert model.class_weight == config["svm"]["class_weight"]


def test_classification_metrics_compute_character_and_plate_accuracy() -> None:
    """Compute character accuracy, exact plate match and confusion matrix labels."""
    metrics = classification_metrics(
        ["1", "2", "1", "2"],
        ["1", "0", "1", "2"],
        ["plate-a", "plate-a", "plate-b", "plate-b"],
    )

    assert metrics["character_accuracy"] == 0.75
    assert metrics["exact_match_accuracy"] == 0.5
    assert metrics["confusion_matrix_labels"] == ["0", "1", "2"]
    assert metrics["confusion_matrix"] == [[0, 0, 0], [0, 2, 0], [1, 0, 1]]


def test_segmentation_evaluation_measures_test_plates_only(tmp_path: Path) -> None:
    """Count exact segments on test crops while ignoring train plate images."""
    plates = tmp_path / "plates"
    plates.mkdir()
    test_plate = np.full((60, 160), 255, dtype=np.uint8)
    cv2.rectangle(test_plate, (30, 15), (42, 45), 0, thickness=-1)
    cv2.rectangle(test_plate, (90, 15), (102, 45), 0, thickness=-1)
    cv2.imwrite(str(plates / "test.png"), test_plate)
    cv2.imwrite(str(plates / "train.png"), test_plate)
    manifest = plates / "plates.csv"
    manifest.write_text(
        "plate_id,split,image_path\nplate-test,test,test.png\nplate-train,train,train.png\n",
        encoding="utf-8",
    )
    config = yaml.safe_load(Path("configs/recognition_segments_previous.yaml").read_text(encoding="utf-8"))
    config["rectification"]["enabled"] = False
    config["enhancement"]["clahe"]["enabled"] = False
    config["enhancement"]["denoise"]["enabled"] = False

    correct, total = _test_plate_crops(
        manifest,
        Counter({"plate-test": 2}),
        config,
        CharSegmenter(config["segmentation"]),
    )

    assert (correct, total) == (1, 1)


def test_validator_uses_only_approved_rule_and_applies_output_order(tmp_path: Path) -> None:
    """Match only a validated rule and map the sequence in configured order."""
    formats = tmp_path / "formats.yaml"
    formats.write_text(
        "formats:\n  - name: synthetic\n    pattern: '12'\n    line_count: 1\n    output_order: reverse\n    validated: true\n",
        encoding="utf-8",
    )
    classes = tmp_path / "classes.yaml"
    classes.write_text("classes:\n  - code: '1'\n    display: A\n  - code: '2'\n    display: B\n", encoding="utf-8")
    validator = PlateValidator(formats, classes)
    segments = [
        CharImage(np.zeros((8, 8), dtype=np.uint8), (0, 0, 8, 8), 0),
        CharImage(np.zeros((8, 8), dtype=np.uint8), (9, 0, 17, 8), 0),
    ]

    result = validator.validate(segments, ["1", "2"])

    assert result.is_valid is True
    assert result.text == "BA"
    assert result.status == "completed"


def test_validator_does_not_apply_unvalidated_format(tmp_path: Path) -> None:
    """Unconfirmed format candidates cannot produce a recognized plate text."""
    formats = tmp_path / "formats.yaml"
    formats.write_text(
        "formats:\n  - name: candidate\n    pattern: '12'\n    line_count: 1\n    output_order: spatial\n    validated: false\n",
        encoding="utf-8",
    )
    classes = tmp_path / "classes.yaml"
    classes.write_text("classes:\n  - code: '1'\n    display: A\n  - code: '2'\n    display: B\n", encoding="utf-8")
    validator = PlateValidator(formats, classes)
    segments = [
        CharImage(np.zeros((8, 8), dtype=np.uint8), (0, 0, 8, 8), 0),
        CharImage(np.zeros((8, 8), dtype=np.uint8), (9, 0, 17, 8), 0),
    ]

    result = validator.validate(segments, ["1", "2"])

    assert result.is_valid is False
    assert result.text == ""
    assert result.status == "not_recognized"


class FakeSegmenter:
    """Return a predefined set of segments for recognizer tests."""

    def __init__(self, segments):
        self.segments = segments

    def segment(self, _plate_image):
        return self.segments


class FakeExtractor:
    """Return a small deterministic descriptor for each segment."""

    def extract(self, _character):
        return np.array([1.0, 0.0], dtype=np.float32)


class FakeSVM:
    """Provide controlled class probabilities."""

    classes_ = np.array(["1", "2"])

    def __init__(self, probabilities):
        self.probabilities = np.asarray(probabilities)

    def predict_proba(self, _features):
        return self.probabilities


class FakeValidator:
    """Return a preconfigured format validation outcome."""

    def __init__(self, result):
        self.result = result

    def validate(self, _segments, _labels):
        return self.result


def test_svm_recognizer_empty_segmentation_is_not_recognized() -> None:
    """Do not ask the classifier to invent a result without segments."""
    recognizer = SVMRecognizer(FakeSegmenter([]), FakeExtractor(), FakeSVM([]), FakeValidator(None), config_path=SEGMENTS_CONFIG)

    result = recognizer.recognize(np.zeros((20, 60), dtype=np.uint8))

    assert result == RecognitionResult("", 0.0, Status.NOT_RECOGNIZED)


def test_svm_recognizer_returns_not_recognized_for_invalid_count() -> None:
    """An invalid format/count produces an empty not-recognized result."""
    segments = [CharImage(np.zeros((8, 8), dtype=np.uint8), (0, 0, 8, 8), 0)]
    invalid = ValidationResult(False, "", "longueur incohérente", Status.NOT_RECOGNIZED)
    recognizer = SVMRecognizer(
        FakeSegmenter(segments), FakeExtractor(), FakeSVM([[0.9, 0.1]]), FakeValidator(invalid), config_path=SEGMENTS_CONFIG
    )

    result = recognizer.recognize(np.zeros((20, 60), dtype=np.uint8))

    assert result.text == ""
    assert result.confidence == pytest.approx(0.9)
    assert result.status == Status.NOT_RECOGNIZED


def test_svm_recognizer_uses_minimum_character_confidence_and_threshold(tmp_path: Path) -> None:
    """Use the weakest per-character probability and suppress low-confidence text."""
    segments = [
        CharImage(np.zeros((8, 8), dtype=np.uint8), (0, 0, 8, 8), 0),
        CharImage(np.zeros((8, 8), dtype=np.uint8), (9, 0, 17, 8), 0),
    ]
    valid = ValidationResult(True, "12", "synthetic", Status.COMPLETED)
    config = yaml.safe_load(Path("configs/recognition_segments_previous.yaml").read_text(encoding="utf-8"))
    config["recognition"]["min_character_confidence"] = 0.7
    config_path = tmp_path / "recognition.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    recognizer = SVMRecognizer(
        FakeSegmenter(segments),
        FakeExtractor(),
        FakeSVM([[0.9, 0.1], [0.4, 0.6]]),
        FakeValidator(valid),
        config_path=config_path,
    )

    result = recognizer.recognize(np.zeros((20, 60), dtype=np.uint8))

    assert result.text == ""
    assert result.confidence == pytest.approx(0.6)
    assert result.status == Status.LOW_CONFIDENCE


def test_svm_recognizer_returns_validated_text_when_confident() -> None:
    """Return only validator-approved text when all characters meet threshold."""
    segments = [CharImage(np.zeros((8, 8), dtype=np.uint8), (0, 0, 8, 8), 0)]
    valid = ValidationResult(True, "1", "synthetic", Status.COMPLETED)
    recognizer = SVMRecognizer(
        FakeSegmenter(segments), FakeExtractor(), FakeSVM([[0.8, 0.2]]), FakeValidator(valid), config_path=SEGMENTS_CONFIG
    )

    result = recognizer.recognize(np.zeros((20, 60), dtype=np.uint8))

    assert result == RecognitionResult("1", 0.8, Status.COMPLETED)


def test_extract_plate_adds_proportional_margin_inside_bounds() -> None:
    """Expand a box by the configured ratio and clip the crop to the image."""
    image = np.zeros((20, 30, 3), dtype=np.uint8)

    crop = extract_plate(image, (2, 3, 12, 13), margin=0.1)

    assert crop.shape == (12, 12, 3)


def test_extract_plate_clips_box_and_margin_at_image_edges() -> None:
    """Never index outside image bounds when a box crosses an edge."""
    image = np.zeros((10, 12), dtype=np.uint8)

    crop = extract_plate(image, (-4, -3, 5, 6), margin=0.5)

    assert crop.shape == (10, 10)


def test_extract_plate_returns_empty_crop_when_box_is_outside_image() -> None:
    """Return an empty crop if a valid box has no overlap with the image."""
    image = np.zeros((10, 12, 3), dtype=np.uint8)

    crop = extract_plate(image, (20, 20, 25, 25), margin=0.0)

    assert crop.shape == (0, 0, 3)


@pytest.mark.parametrize(
    "bbox",
    [
        (2, 2, 2, 5),
        (2, 5, 1, 6),
    ],
)
def test_extract_plate_rejects_degenerate_boxes(bbox: tuple[int, int, int, int]) -> None:
    """Reject boxes without positive area."""
    with pytest.raises(ValueError, match="largeur et une hauteur positives"):
        extract_plate(np.zeros((10, 10), dtype=np.uint8), bbox)


def test_segmenter_rejects_tall_separator_and_keeps_digit_one() -> None:
    """Une barre centrale haute est exclue; le chiffre fin reste présent."""
    plate = np.full((80, 320), 255, dtype=np.uint8)
    for x in (20, 50, 80, 110, 140, 260):
        cv2.rectangle(plate, (x, 20), (x + 12, 60), 0, -1)
    cv2.rectangle(plate, (175, 12), (182, 68), 0, -1)
    cv2.rectangle(plate, (210, 20), (216, 60), 0, -1)
    config = {**RECOGNITION_CONFIG["segmentation"], "separator_min_candidates": 8, "separator_min_remaining": 7}
    segments = CharSegmenter(config).segment(plate)
    assert len(segments) == 7
    assert any(205 <= char.bbox[0] <= 215 for char in segments)
    assert not any(170 <= char.bbox[0] <= 180 for char in segments)


def test_separator_filter_preserves_ambiguous_valid_count() -> None:
    """Une forme de 1 ou de أ ne doit pas être retirée d'un compte déjà plausible."""
    boxes = [(10 + i * 20, 10, 20 + i * 20, 50) for i in range(7)]
    boxes.append((175, 8, 182, 65))
    assert SEGMENTER._remove_separators(boxes, 320) == boxes


def test_separator_filter_does_not_change_foreground_polarity() -> None:
    """Le filtre modifie les boîtes, jamais les pixels des caractères restants."""
    plate = np.full((80, 320), 255, dtype=np.uint8)
    for x in (10, 40, 70, 100, 130, 220, 250, 280):
        cv2.rectangle(plate, (x, 20), (x + 10, 60), 0, -1)
    cv2.rectangle(plate, (175, 8), (182, 68), 0, -1)
    segments = SEGMENTER.segment(plate)
    assert len(segments) == 8
    assert all(char.image.mean() > 200 for char in segments)


def test_normalized_hog_keeps_thin_glyph_edges_and_aspect() -> None:
    """Une hampe pleine reçoit une marge et garde un HOG non nul."""
    config = {**RECOGNITION_CONFIG["features"], "normalization": {
        "enabled": True, "margin_ratio": 0.125, "background_threshold": 127,
    }}
    extractor = HOGFeatureExtractor(config)
    glyph = np.full((24, 4), 255, dtype=np.uint8)
    normalized = extractor._normalize_glyph(glyph)
    yy, xx = np.where(normalized > 0)
    assert len(xx) > 0
    assert xx.max() - xx.min() < yy.max() - yy.min()
    assert not normalized[0].any()
    assert not normalized[-1].any()
    assert np.linalg.norm(extractor.extract(glyph)) > 0


def test_normalized_hog_is_consistent_for_opposite_polarities() -> None:
    """Le fond blanc et le fond noir donnent le même descripteur normalisé."""
    config = {**RECOGNITION_CONFIG["features"], "normalization": {
        "enabled": True, "margin_ratio": 0.125, "background_threshold": 127,
    }}
    extractor = HOGFeatureExtractor(config)
    glyph = np.zeros((30, 20), dtype=np.uint8)
    cv2.putText(glyph, "5", (2, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.8, 255, 2)
    assert np.allclose(extractor.extract(glyph), extractor.extract(255 - glyph))


def test_recognizer_preprocessing_matches_training_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    """L'inférence applique la rectification puis l'amélioration avant segmentation."""
    import src.pipeline.svm_recognizer as module

    original = np.zeros((20, 60), dtype=np.uint8)
    rectified = original + 10
    enhanced = original + 20
    calls = []

    def rectify(image, **params):
        assert image is original
        assert params == RECOGNITION_CONFIG["rectification"]
        calls.append("rectification")
        return rectified

    def enhance(image, **params):
        assert image is rectified
        assert params == RECOGNITION_CONFIG["enhancement"]
        calls.append("enhancement")
        return enhanced

    class Segmenter:
        def segment(self, image):
            assert image is enhanced
            calls.append("segmentation")
            return []

    monkeypatch.setattr(module, "rectify_plate", rectify)
    monkeypatch.setattr(module, "enhance_plate", enhance)
    recognizer = SVMRecognizer(Segmenter(), FakeExtractor(), FakeSVM([]), FakeValidator(None), config_path=SEGMENTS_CONFIG)
    assert recognizer.recognize(original).status == Status.NOT_RECOGNIZED
    assert calls == ["rectification", "enhancement", "segmentation"]


def test_recognizer_returns_empty_result_for_empty_crop() -> None:
    """Un crop vide n'est ni prétraité ni classifié."""
    recognizer = SVMRecognizer(FakeSegmenter([]), FakeExtractor(), FakeSVM([]), FakeValidator(None), config_path=SEGMENTS_CONFIG)
    assert recognizer.recognize(np.empty((0, 0), dtype=np.uint8)) == RecognitionResult("", 0.0, Status.NOT_RECOGNIZED)
