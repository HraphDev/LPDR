"""Segmentation par candidats OpenCV et décodage en treillis contraint par le format."""

from pathlib import Path

import cv2
import numpy as np
import pytest
import yaml

from ml.recognition.features import CandidateFeatureExtractor
from src.core.types import CharImage, Status
from src.pipeline.candidate_segmenter import CandidateSegmenter
from src.pipeline.lattice_decoder import LatticeDecoder
from src.pipeline.svm_recognizer import SVMRecognizer

ROOT = Path(__file__).resolve().parents[1]
FORMATS = yaml.safe_load((ROOT / "configs/plate_formats.yaml").read_text(encoding="utf-8"))["formats"]
DECODER = {"max_overlap_ratio": 0.25, "max_gap_height_ratio": 0.9, "letter_gap_height_ratio": 2.0,
           "digit_height_ratio_range": [0.75, 1.33], "center_tolerance_ratio": 0.2, "max_digit_height_spread": 1.5,
           "min_candidate_probability": 0.05}
CANDIDATES = {"adaptive_block_height_ratios": [0.6], "adaptive_offsets": [7], "frame_line_kernel_width_ratio": 0.2,
              "min_component_area": 6, "max_component_height_ratio": 0.98, "max_union_neighbours": 11,
              "max_union_gap_pixels": 3, "split_min_height_ratio": 0.3, "split_min_width_to_height": 0.55,
              "split_max_parts": 3, "candidate_height_ratio_range": [0.1, 1.0], "candidate_max_width_ratio": 0.3,
              "candidate_max_height_to_width": 8, "candidate_max_width_to_height": 2.5, "dedupe_iou": 0.8,
              "max_candidates": 1500}
CLASSES = [str(d) for d in range(10)] + ["a", "b", "d", "h", "waw", "reject"]


def one_hot(rows: list[tuple[str, float]]) -> np.ndarray:
    """Probabilités : la classe donnée reçoit p, le reste va à reject."""
    matrix = np.zeros((len(rows), len(CLASSES)))
    for index, (code, value) in enumerate(rows):
        matrix[index, CLASSES.index(code)] = value
        matrix[index, CLASSES.index("reject")] += 1 - value
    return matrix


def digit_boxes(count: int, start: int = 10, step: int = 22) -> list[tuple[int, int, int, int]]:
    return [(start + step * i, 10, start + step * i + 18, 50) for i in range(count)]


def test_decoder_reads_structured_plate_and_skips_rejected_candidates() -> None:
    boxes = [*digit_boxes(3), (75, 20, 95, 45), (100, 10, 118, 50), (42, 12, 50, 48)]
    probabilities = one_hot([("1", .99), ("2", .98), ("3", .97), ("a", .95), ("4", .96), ("1", .05)])
    path = LatticeDecoder(FORMATS, DECODER).decode(boxes, probabilities, CLASSES, 60)
    assert path is not None and path.labels == ["1", "2", "3", "a", "4"]
    assert path.indices == [0, 1, 2, 3, 4]
    assert min(path.probabilities) == pytest.approx(.95)


def test_decoder_never_invents_a_missing_letter_or_province() -> None:
    probabilities = one_hot([("1", .99)] * 4)
    assert LatticeDecoder(FORMATS, DECODER).decode(digit_boxes(4), probabilities, CLASSES, 60) is None


def test_decoder_rejects_digits_of_inconsistent_height() -> None:
    boxes = [(10, 10, 28, 50), (32, 30, 50, 45), (54, 10, 72, 50), (80, 20, 98, 45), (104, 10, 122, 50)]
    probabilities = one_hot([("1", .99), ("2", .99), ("3", .99), ("a", .99), ("4", .99)])
    path = LatticeDecoder(FORMATS, DECODER).decode(boxes, probabilities, CLASSES, 60)
    assert path is None or path.indices != [0, 1, 2, 3, 4]


def test_decoder_requires_validated_structure_and_valid_parameters() -> None:
    with pytest.raises(ValueError, match="structure"):
        LatticeDecoder([{**FORMATS[0], "validated": False}], DECODER)
    with pytest.raises(ValueError, match="invalides"):
        LatticeDecoder(FORMATS, {**DECODER, "letter_gap_height_ratio": 0.1})


def synthetic_plate(text: str = "12345") -> np.ndarray:
    image = np.full((60, 240, 3), 235, np.uint8)
    cv2.rectangle(image, (1, 1), (238, 58), (20, 20, 20), 2)
    cv2.putText(image, text, (12, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (15, 15, 15), 3)
    return image


def test_candidate_segmenter_finds_each_digit_and_keeps_order() -> None:
    candidates = CandidateSegmenter(CANDIDATES).propose(synthetic_plate())
    boxes = [c.bbox for c in candidates]
    assert boxes == sorted(boxes)
    assert all(c.image.ndim == 2 and c.image.shape == (c.bbox[3] - c.bbox[1], c.bbox[2] - c.bbox[0]) for c in candidates)
    tall = [b for b in boxes if b[3] - b[1] >= 25 and b[2] - b[0] <= 35]
    assert len({b[0] // 20 for b in tall}) >= 5


def test_candidate_segmenter_handles_blank_and_invalid_inputs() -> None:
    segmenter = CandidateSegmenter(CANDIDATES)
    assert segmenter.propose(np.full((40, 120), 200, np.uint8)) == []
    assert segmenter.propose(np.zeros((2, 2), np.uint8)) == []
    with pytest.raises(ValueError):
        segmenter.propose(np.zeros((3, 3, 3, 3), np.uint8))
    with pytest.raises(ValueError, match="invalides"):
        CandidateSegmenter({**CANDIDATES, "dedupe_iou": 0})


def test_candidate_features_are_finite_and_include_geometry() -> None:
    config = yaml.safe_load((ROOT / "configs/recognition.yaml").read_text(encoding="utf-8"))["features"]
    extractor = CandidateFeatureExtractor(config)
    glyph = np.full((40, 20), 230, np.uint8)
    cv2.line(glyph, (10, 4), (10, 36), 20, 3)
    dark = extractor.extract_candidate(CharImage(glyph, (5, 10, 25, 50), 0), 60)
    assert np.isfinite(dark).all() and dark.dtype == np.float32
    with pytest.raises(ValueError):
        extractor.extract_candidate(CharImage(glyph, (5, 10, 25, 50), 0), 0)
    assert dark[-4:] == pytest.approx([20 / 60, 40 / 60, 30 / 60, 2.0])


def test_recognizer_lattice_mode_requires_components(tmp_path: Path) -> None:
    config = yaml.safe_load((ROOT / "configs/recognition.yaml").read_text(encoding="utf-8"))
    config["recognition"]["decoding"] = "lattice"
    path = tmp_path / "recognition.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    with pytest.raises(ValueError, match="treillis"):
        SVMRecognizer(segmenter=None, extractor=object(), svm=None, validator=None, config_path=path)


def test_recognizer_lattice_mode_returns_not_recognized_without_path(tmp_path: Path) -> None:
    config = yaml.safe_load((ROOT / "configs/recognition.yaml").read_text(encoding="utf-8"))
    config["recognition"]["decoding"] = "lattice"
    path = tmp_path / "recognition.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    extractor = CandidateFeatureExtractor(config["features"])

    class AllReject:
        classes_ = np.asarray(CLASSES)

        def predict_proba(self, features):
            return one_hot([("1", 0.01)] * len(features))

    recognizer = SVMRecognizer(segmenter=None, extractor=extractor, svm=AllReject(), validator=None, config_path=path,
                               candidate_segmenter=CandidateSegmenter(CANDIDATES), lattice_decoder=LatticeDecoder(FORMATS, DECODER))
    result = recognizer.recognize_prepared_lattice(synthetic_plate())
    assert result.status == Status.NOT_RECOGNIZED and result.text == ""


def test_alignment_places_a_known_reading_without_changing_it() -> None:
    boxes = [*digit_boxes(3), (75, 20, 95, 45), (100, 10, 118, 50), (42, 12, 50, 48)]
    probabilities = one_hot([("1", .4), ("2", .3), ("3", .2), ("a", .1), ("4", .3), ("1", .05)])
    decoder = LatticeDecoder(FORMATS, DECODER)
    path = decoder.align(boxes, probabilities, CLASSES, ["1", "2", "3", "a", "4"], 60, letter_positions=[3])
    assert path is not None and path.indices == [0, 1, 2, 3, 4] and path.labels == ["1", "2", "3", "a", "4"]
    assert decoder.align(boxes, probabilities, CLASSES, ["1"] * 7, 60) is None
    assert decoder.align(boxes, probabilities, CLASSES, ["x"], 60) is None


def test_structural_negatives_target_separators_and_merged_digits() -> None:
    from ml.recognition.lattice_training import iou, structural_negatives

    truth = [(10, 10, 20, 40), (22, 10, 32, 40), (60, 10, 64, 40)]  # deux chiffres puis un « 1 »
    boxes = [(10, 10, 20, 40),   # chiffre exact : jamais négatif
             (40, 5, 43, 45),    # trait fin et haut hors caractère : séparateur
             (10, 10, 32, 40),   # union de deux chiffres
             (59, 9, 65, 41),    # « 1 » un peu large : reste un caractère
             (70, 30, 80, 34)]   # petite tache : ni fine ni fusionnée
    overlaps = np.asarray([[iou(b, t) for t in truth] for b in boxes])
    settings = {"thin_min_height_ratio": 0.8, "thin_max_width_ratio": 0.45, "thin_max_inside_ratio": 0.5, "merged_min_coverage": 0.6}
    assert structural_negatives(boxes, truth, overlaps, settings).tolist() == [1, 2]
    assert structural_negatives([], truth, np.zeros((0, 3)), settings).tolist() == []


def test_application_uses_frozen_dual_reader_configuration() -> None:
    """L'application lit la configuration figée à deux lecteurs (SVM v1 + note de boîte, 5 CRNN par vote, accord seul)."""
    import hashlib

    app = yaml.safe_load((ROOT / "configs/recognition.yaml").read_text(encoding="utf-8"))
    frozen = yaml.safe_load((ROOT / "configs/recognition_dual_v4_frozen.yaml").read_text(encoding="utf-8"))
    reader = frozen["second_reader"]
    assert reader["rule"] == "agree" and reader["ensemble_method"] == "vote" and len(reader["ensemble"]) == 4
    for model in [{"path": reader["weights_path"], "sha256": reader["weights_sha256"]}, *reader["ensemble"]]:
        if (ROOT / model["path"]).is_file():
            assert hashlib.sha256((ROOT / model["path"]).read_bytes()).hexdigest() == model["sha256"]
    v1 = yaml.safe_load((ROOT / "configs/recognition_lattice_frozen.yaml").read_text(encoding="utf-8"))
    # Seuls ajouts autorisés (décisions du 2026-12-22) : essai « deux lignes », troisième lecteur, coupe « MA ».
    added = {"two_line", "third_reader", "ma_plate"}
    assert set(app) - set(frozen) <= added
    assert {key: value for key, value in app.items() if key not in added} == frozen
    assert frozen["artifact"]["weights_sha256"] == v1["artifact"]["weights_sha256"], "Le SVM doit rester v1"
    scorer = ROOT / frozen["box_scorer"]["weights_path"]
    if scorer.is_file():
        assert hashlib.sha256(scorer.read_bytes()).hexdigest() == frozen["box_scorer"]["weights_sha256"]
    backend = yaml.safe_load((ROOT / "configs/backend.yaml").read_text(encoding="utf-8"))
    assert backend["inference"]["recognizer_weights"] == frozen["artifact"]["weights_path"]
    weights = ROOT / frozen["artifact"]["weights_path"]
    if weights.is_file():
        assert hashlib.sha256(weights.read_bytes()).hexdigest() == frozen["artifact"]["weights_sha256"]
