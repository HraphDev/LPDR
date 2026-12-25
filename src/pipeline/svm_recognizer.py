"""Assemble segmentation, HOG, SVM probabilities and format validation."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from ml.preprocessing.enhancement import enhance_plate
from ml.preprocessing.rectification import rectify_plate
from src.core.types import RecognitionResult, Status
from src.pipeline.ma_plate import leading_serial, split_ma_prefix


class SVMRecognizer:
    """Recognize a plate crop using OpenCV segmentation and a fitted SVM."""

    def __init__(
        self,
        segmenter: Any,
        extractor: Any,
        svm: Any,
        validator: Any,
        config_path: str | Path | None = None,
        candidate_segmenter: Any | None = None,
        lattice_decoder: Any | None = None,
        box_scorer: Any | None = None,
        second_reader: Any | None = None,
        third_reader: Any | None = None,
    ) -> None:
        """Wire pipeline components and load the configured confidence threshold.

        With `recognition.decoding: lattice`, `candidate_segmenter` proposes overlapping
        OpenCV candidates, the SVM scores them (including a `reject` class) and
        `lattice_decoder` keeps one path that fits an approved plate structure. An optional
        `box_scorer` (segmentation only) reweights those probabilities by how much each
        candidate looks like a whole character; it never chooses the character class.
        With a `second_reader` (rule `agree`), a lattice reading is accepted only when an
        independent reader of the whole plate returns exactly the same codes.
        A `third_reader` is asked only about refused plates and can only confirm one of those
        two readings, field by field.
        """
        self.segmenter = segmenter
        self.candidate_segmenter = candidate_segmenter
        self.lattice_decoder = lattice_decoder
        self.box_scorer = box_scorer
        self.second_reader = second_reader
        if third_reader is not None and second_reader is None:
            raise ValueError("third_reader exige second_reader")
        self.third_reader = third_reader
        self.extractor = extractor
        self.svm = svm
        self.validator = validator
        if config_path is None:
            config_path = Path(__file__).resolve().parents[2] / "configs/recognition.yaml"
        config = yaml.safe_load(Path(config_path).read_text(encoding="utf-8"))
        self.rectification_config = config["rectification"]
        self.enhancement_config = config["enhancement"]
        self.min_character_confidence = float(config["recognition"]["min_character_confidence"])
        self.format_aware_decoding = bool(config["recognition"].get("format_aware_decoding", False))
        self.decoding = str(config["recognition"].get("decoding", "segments"))
        self.lattice_confidence = str(config["recognition"].get("confidence", "min_probability"))
        if self.lattice_confidence not in {"min_probability", "min_probability_and_unexplained", "min_character_odds"}:
            raise ValueError("recognition.confidence inconnu")
        if self.decoding not in {"segments", "lattice"}:
            raise ValueError("recognition.decoding doit être segments ou lattice")
        if self.decoding == "lattice" and (candidate_segmenter is None or lattice_decoder is None
                                           or not hasattr(extractor, "extract_candidate")):
            raise ValueError("Le décodage en treillis exige candidats, décodeur et extracteur de candidats")
        if not 0.0 <= self.min_character_confidence <= 1.0:
            raise ValueError("min_character_confidence doit être compris entre 0 et 1")
        two_line = config.get("two_line", {})
        self.two_line = None
        if two_line.get("enabled", False):
            from src.pipeline.two_line import TwoLineFlattener

            self.two_line = TwoLineFlattener(two_line)
        ma_plate = config.get("ma_plate", {})
        self.ma_plate = None
        if ma_plate.get("enabled", False) and third_reader is not None:
            from src.pipeline.ma_plate import MaPlateCutter

            self.ma_plate = MaPlateCutter(ma_plate)

    def _feature(self, character: Any) -> np.ndarray:
        """Extract HOG features using either a callable or `.extract` interface."""
        operation: Callable[[Any], Any] = self.extractor.extract if hasattr(self.extractor, "extract") else self.extractor
        return np.asarray(operation(character), dtype=np.float32)

    def recognize(self, plate_crop: np.ndarray) -> RecognitionResult:
        """Return a validated plate result or a conservative failure status.

        With `two_line.enabled`, a plate that is not read as is gets one second try: if it
        looks like a two-line plate, it is rejoined as one line and read again. The second
        try is kept only when it is fully accepted, so a plate read today never changes.
        A plate still refused goes to the optional third reader. If that reader sees the
        "MA" code of the 2026 plates, the part after the bar is read once more.
        """
        if plate_crop.size == 0:
            return RecognitionResult(text="", confidence=0.0, status=Status.NOT_RECOGNIZED)
        readings: dict[str, tuple[list[str], float]] = {}
        result = self._recognize_crop(plate_crop, readings)
        if result.status == Status.COMPLETED:
            return result
        single_line = self.two_line.flatten(plate_crop) if self.two_line is not None else None
        if single_line is not None:
            retry = self._recognize_crop(single_line)
            if retry.status == Status.COMPLETED:
                return retry
        return self._ask_third_reader(plate_crop, readings) or result

    def _ask_third_reader(
        self, plate_crop: np.ndarray, readings: dict[str, tuple[list[str], float]],
    ) -> RecognitionResult | None:
        """Keep the SVM or CRNN reading confirmed field by field; its own confidence is reported."""
        if self.third_reader is None:
            return None
        without_ma = self.ma_plate.cut(plate_crop) if self.ma_plate is not None else None
        if not readings and without_ma is None:
            return None
        has_ma, text = split_ma_prefix(self.third_reader.read(plate_crop))
        kept = self._confirmed(text, readings)
        if kept is not None or not has_ma or without_ma is None:
            return kept
        return self._read_without_ma(without_ma, text)

    def _read_without_ma(self, crop: np.ndarray, text: str) -> RecognitionResult | None:
        """Read the plate right of the "MA" bar; its serial must be the one the third reader saw."""
        readings: dict[str, tuple[list[str], float]] = {}
        result = self._recognize_crop(crop, readings)
        if result.status != Status.COMPLETED:
            result = self._confirmed(text, readings)
        if result is None or leading_serial(result.text) != leading_serial(text):
            return None
        return result

    def _confirmed(
        self, text: str, readings: dict[str, tuple[list[str], float]],
    ) -> RecognitionResult | None:
        """Return the SVM or CRNN reading that the third reader's text confirms, if any."""
        svm, crnn = (readings.get(name, (None, 0.0))[0] for name in ("svm", "crnn"))
        kept = self.third_reader.confirm(text, svm, crnn)
        if kept is None:
            return None
        validation = self.validator.validate_codes(kept)
        if not validation.is_valid:
            return None
        confidence = readings["svm"][1] if svm == kept else readings["crnn"][1]
        return RecognitionResult(text=validation.text, confidence=float(confidence), status=Status.COMPLETED)

    def _recognize_crop(
        self, plate_crop: np.ndarray, readings: dict[str, tuple[list[str], float]] | None = None,
    ) -> RecognitionResult:
        """Read one crop once, without the two-line second try.

        When a third reader exists, `readings` receives the raw SVM and CRNN codes.
        """
        prepared = rectify_plate(plate_crop, **self.rectification_config)
        prepared = enhance_plate(prepared, **self.enhancement_config)
        if self.decoding == "lattice":
            if self.third_reader is None or readings is None:
                return self.recognize_prepared_lattice(prepared)
            result = self.recognize_prepared_lattice(prepared, readings)
            if result.status != Status.COMPLETED and "crnn" not in readings:
                self._store_crnn(prepared, readings)
            return result
        segments = self.segmenter.segment(prepared)
        if not segments:
            return RecognitionResult(text="", confidence=0.0, status=Status.NOT_RECOGNIZED)

        feature_matrix = np.vstack([self._feature(character) for character in segments])
        probabilities = np.asarray(self.svm.predict_proba(feature_matrix), dtype=float)
        classes = np.asarray(self.svm.classes_)
        if probabilities.ndim != 2 or probabilities.shape != (len(segments), len(classes)):
            raise ValueError("La sortie predict_proba ne correspond pas aux segments et classes du SVM")
        indices = probabilities.argmax(axis=1)
        labels = [str(classes[index]) for index in indices]
        if self.format_aware_decoding:
            labels = self.validator.decode(segments, probabilities, list(map(str, classes)))
            if not labels:
                return RecognitionResult(text="", confidence=0.0, status=Status.NOT_RECOGNIZED)
            index_by_class = {str(code): index for index, code in enumerate(classes)}
            indices = np.asarray([index_by_class[label] for label in labels])
        confidence = float(probabilities[np.arange(len(segments)), indices].min())

        validation = self.validator.validate(segments, labels)
        if not validation.is_valid:
            return RecognitionResult(text="", confidence=confidence, status=validation.status)
        if confidence < self.min_character_confidence:
            return RecognitionResult(text="", confidence=confidence, status=Status.LOW_CONFIDENCE)
        return RecognitionResult(text=validation.text, confidence=confidence, status=Status.COMPLETED)

    def _store_crnn(self, prepared: np.ndarray, readings: dict[str, tuple[list[str], float]]) -> list[str]:
        """Read the plate with the second reader and keep its codes when they form a valid plate."""
        codes, confidence = self.second_reader.read(prepared)
        codes = list(codes)
        if self.validator.validate_codes(codes).is_valid:
            readings["crnn"] = (codes, float(confidence))
        return codes

    def recognize_prepared_lattice(
        self, prepared: np.ndarray, readings: dict[str, tuple[list[str], float]] | None = None,
    ) -> RecognitionResult:
        """Score every OpenCV candidate and keep the best structured path."""
        candidates = self.candidate_segmenter.propose(prepared)
        if not candidates:
            return RecognitionResult(text="", confidence=0.0, status=Status.NOT_RECOGNIZED)
        height = int(prepared.shape[0])
        features = np.vstack([self.extractor.extract_candidate(candidate, height) for candidate in candidates])
        probabilities = np.asarray(self.svm.predict_proba(features), dtype=float)
        classes = [str(code) for code in self.svm.classes_]
        if probabilities.shape != (len(candidates), len(classes)):
            raise ValueError("La sortie predict_proba ne correspond pas aux candidats et classes du SVM")
        if self.box_scorer is not None:
            probabilities = self.box_scorer.adjust(prepared, [candidate.bbox for candidate in candidates], probabilities, classes)
        path = self.lattice_decoder.decode([candidate.bbox for candidate in candidates], probabilities, classes, height)
        if path is None:
            return RecognitionResult(text="", confidence=0.0, status=Status.NOT_RECOGNIZED)
        segments = [candidates[index] for index in path.indices]
        chosen = np.asarray(path.probabilities, dtype=float)
        if self.lattice_confidence == "min_probability_and_unexplained":
            boxes = [candidate.bbox for candidate in candidates]
            confidence = float(min(chosen.min(), 1 - self.lattice_decoder.unexplained_character_probability(
                boxes, probabilities, classes, path)))
        elif self.lattice_confidence == "min_character_odds":
            reject = probabilities[path.indices, classes.index("reject")]
            confidence = float((chosen / (chosen + reject + 1e-9)).min())
        else:
            confidence = float(chosen.min())
        if readings is not None:
            readings["svm"] = (list(path.labels), confidence)
        validation = self.validator.validate(segments, path.labels)
        if not validation.is_valid:
            return RecognitionResult(text="", confidence=confidence, status=validation.status)
        if self.second_reader is not None:
            codes = self._store_crnn(prepared, readings) if readings is not None else self.second_reader.read(prepared)[0]
            agree = list(codes) == list(path.labels)
            primary_alone = getattr(self.second_reader, "rule", "agree") == "agree_or_primary" and confidence >= self.min_character_confidence
            if not (agree or primary_alone):
                return RecognitionResult(text="", confidence=confidence, status=Status.LOW_CONFIDENCE)
            return RecognitionResult(text=validation.text, confidence=confidence, status=Status.COMPLETED)
        if confidence < self.min_character_confidence:
            return RecognitionResult(text="", confidence=confidence, status=Status.LOW_CONFIDENCE)
        return RecognitionResult(text=validation.text, confidence=confidence, status=Status.COMPLETED)
