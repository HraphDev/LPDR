"""Aggregate repeated plate readings for a single IoU track."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from src.core.types import PlateResult, RecognitionResult, Status


@dataclass
class _ReadingStats:
    """Confidence-weighted statistics for one candidate plate string."""

    count: int = 0
    confidence_sum: float = 0.0
    confidence_square_sum: float = 0.0
    max_confidence: float = 0.0
    completed_count: int = 0


class TrackVoteAggregator:
    """Choose one repeated recognition per track using confidence-weighted votes."""

    def __init__(self, config: Mapping[str, Any]) -> None:
        """Initialize vote and tie-break policies from video configuration."""
        self.method = str(config["method"])
        self.tie_break = str(config["tie_break"])
        if self.method != "confidence_weighted_frequency":
            raise ValueError(f"Méthode de vote non prise en charge : {self.method}")
        if self.tie_break != "highest_individual_confidence":
            raise ValueError(f"Départage non pris en charge : {self.tie_break}")
        self._votes: dict[int, dict[str, _ReadingStats]] = defaultdict(dict)

    def add(self, track_id: int, result: PlateResult | RecognitionResult) -> None:
        """Accumulate one non-empty completed or low-confidence reading."""
        if track_id <= 0:
            raise ValueError("track_id doit être positif")
        self._votes.setdefault(track_id, {})
        text = result.plate_text if isinstance(result, PlateResult) else result.text
        if not text or result.status not in {Status.COMPLETED, Status.LOW_CONFIDENCE}:
            return
        confidence = float(result.confidence)
        if not 0.0 <= confidence <= 1.0:
            raise ValueError("La confiance doit être comprise entre 0 et 1")
        stats = self._votes[track_id].setdefault(text, _ReadingStats())
        stats.count += 1
        stats.confidence_sum += confidence
        stats.confidence_square_sum += confidence * confidence
        stats.max_confidence = max(stats.max_confidence, confidence)
        stats.completed_count += result.status == Status.COMPLETED

    def finalize(self, track_id: int) -> RecognitionResult:
        """Return the weighted winning string or not-recognized if no vote exists."""
        candidates = self._votes.get(track_id, {})
        if not candidates:
            return RecognitionResult("", 0.0, Status.NOT_RECOGNIZED)
        text, stats = max(
            candidates.items(),
            key=lambda item: (
                item[1].confidence_sum,
                item[1].max_confidence,
                item[0],
            ),
        )
        confidence = stats.confidence_square_sum / stats.confidence_sum if stats.confidence_sum else 0.0
        status = Status.COMPLETED if stats.completed_count else Status.LOW_CONFIDENCE
        return RecognitionResult(text, confidence, status)

    def finalize_all(self) -> dict[int, RecognitionResult]:
        """Return final votes for every track that received at least one reading."""
        return {track_id: self.finalize(track_id) for track_id in sorted(self._votes)}
