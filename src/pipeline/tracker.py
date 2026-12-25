"""Associate consecutive plate detections with a greedy IoU tracker."""

from __future__ import annotations

from dataclasses import dataclass

from src.core.types import Detection, TrackAssignment


@dataclass
class _ActiveTrack:
    """Mutable state for one active track."""

    bbox: tuple[int, int, int, int]
    missed_frames: int = 0


def intersection_over_union(first: tuple[int, int, int, int], second: tuple[int, int, int, int]) -> float:
    """Compute IoU for two pixel-space boxes in ``x1, y1, x2, y2`` order."""
    first_area = max(0, first[2] - first[0]) * max(0, first[3] - first[1])
    second_area = max(0, second[2] - second[0]) * max(0, second[3] - second[1])
    intersection_width = max(0, min(first[2], second[2]) - max(first[0], second[0]))
    intersection_height = max(0, min(first[3], second[3]) - max(first[1], second[1]))
    intersection = intersection_width * intersection_height
    union = first_area + second_area - intersection
    return intersection / union if union > 0 else 0.0


class IoUTracker:
    """Greedily match detections between consecutive frames using box IoU."""

    def __init__(self, iou_threshold: float, max_missed_frames: int) -> None:
        """Set association threshold and track expiry from video configuration."""
        if not 0.0 <= iou_threshold <= 1.0:
            raise ValueError("iou_threshold doit être compris entre 0 et 1")
        if max_missed_frames < 0:
            raise ValueError("max_missed_frames doit être positif ou nul")
        self.iou_threshold = iou_threshold
        self.max_missed_frames = max_missed_frames
        self._tracks: dict[int, _ActiveTrack] = {}
        self._next_track_id = 1

    def update(self, detections: list[Detection]) -> list[TrackAssignment]:
        """Assign each detection a stable local ID when its IoU match is adequate."""
        pairs = [
            (intersection_over_union(track.bbox, detection.bbox), track_id, detection_index)
            for track_id, track in self._tracks.items()
            for detection_index, detection in enumerate(detections)
        ]
        pairs.sort(reverse=True)
        matched_tracks: set[int] = set()
        matched_detections: set[int] = set()
        assignments: dict[int, int] = {}
        for score, track_id, detection_index in pairs:
            if score <= 0.0 or score < self.iou_threshold:
                break
            if track_id in matched_tracks or detection_index in matched_detections:
                continue
            matched_tracks.add(track_id)
            matched_detections.add(detection_index)
            assignments[detection_index] = track_id

        for track_id in list(self._tracks):
            track = self._tracks[track_id]
            if track_id in matched_tracks:
                continue
            track.missed_frames += 1
            if track.missed_frames > self.max_missed_frames:
                del self._tracks[track_id]

        results: list[TrackAssignment] = []
        for detection_index, detection in enumerate(detections):
            track_id = assignments.get(detection_index)
            if track_id is None:
                track_id = self._next_track_id
                self._next_track_id += 1
                self._tracks[track_id] = _ActiveTrack(detection.bbox)
            else:
                self._tracks[track_id] = _ActiveTrack(detection.bbox)
            results.append(TrackAssignment(track_id, detection))
        return results
