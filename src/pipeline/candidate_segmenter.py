"""Over-segment a prepared plate into overlapping OpenCV character candidates."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import cv2
import numpy as np

from src.core.types import CharImage

Box = tuple[int, int, int, int]


class CandidateSegmenter:
    """Propose many plausible glyph boxes; the SVM and the lattice decoder choose among them.

    Candidates come from several global/adaptive binarizations of both polarities, with and
    without long horizontal frame lines, plus unions of neighbouring components (dots, hamza,
    broken strokes) and cuts of wide components at column-projection minima (touching glyphs).
    Each candidate carries the grayscale crop, so features do not depend on one threshold.
    """

    def __init__(self, config: Mapping[str, Any]) -> None:
        """Read candidate generation limits from `segmentation.candidates`."""
        self.block_ratios = tuple(float(value) for value in config["adaptive_block_height_ratios"])
        self.offsets = tuple(float(value) for value in config["adaptive_offsets"])
        self.line_kernel_ratio = float(config["frame_line_kernel_width_ratio"])
        self.min_area = int(config["min_component_area"])
        self.max_component_height = float(config["max_component_height_ratio"])
        self.neighbours = int(config["max_union_neighbours"])
        self.union_gap = int(config["max_union_gap_pixels"])
        self.split_min_height = float(config["split_min_height_ratio"])
        self.split_min_aspect = float(config["split_min_width_to_height"])
        self.split_max_parts = int(config["split_max_parts"])
        self.height_range = tuple(float(value) for value in config["candidate_height_ratio_range"])
        self.max_width_ratio = float(config["candidate_max_width_ratio"])
        self.max_tall_aspect = float(config["candidate_max_height_to_width"])
        self.max_wide_aspect = float(config["candidate_max_width_to_height"])
        self.dedupe_iou = float(config["dedupe_iou"])
        self.max_candidates = int(config["max_candidates"])
        if (not self.block_ratios or any(value <= 0 for value in self.block_ratios) or not 0 < self.line_kernel_ratio <= 1
                or not 0 < self.height_range[0] < self.height_range[1] <= 1 or not 0 < self.dedupe_iou <= 1
                or self.max_candidates < 1 or self.split_max_parts < 2 or self.neighbours < 0):
            raise ValueError("Paramètres de génération des candidats invalides")

    def _binarizations(self, gray: np.ndarray) -> list[np.ndarray]:
        height, width = gray.shape
        limit = min(height, width)
        limit = limit if limit % 2 else limit - 1
        masks = []
        for polarity in (cv2.THRESH_BINARY_INV, cv2.THRESH_BINARY):
            masks.append(cv2.threshold(gray, 0, 255, polarity + cv2.THRESH_OTSU)[1])
            for ratio in self.block_ratios:
                block = min(max(3, round(height * ratio) | 1), limit)
                if block < 3:
                    continue
                masks.extend(cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, polarity, block, offset)
                             for offset in self.offsets)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (max(3, int(width * self.line_kernel_ratio)), 1))
        return [variant for mask in masks for variant in (mask, cv2.subtract(mask, cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)))]

    @staticmethod
    def _tight(mask: np.ndarray, box: Box) -> Box | None:
        x1, y1, x2, y2 = box
        ys, xs = np.nonzero(mask[y1:y2, x1:x2])
        if not len(ys):
            return None
        return (x1 + int(xs.min()), y1 + int(ys.min()), x1 + int(xs.max()) + 1, y1 + int(ys.max()) + 1)

    def _splits(self, mask: np.ndarray, box: Box) -> list[Box]:
        """Cut a wide component at local minima of its column projection."""
        x1, y1, x2, y2 = box
        width, height = x2 - x1, y2 - y1
        if width < self.split_min_aspect * height or width < 6:
            return []
        column = np.convolve((mask[y1:y2, x1:x2] > 0).sum(axis=0).astype(float), np.ones(3) / 3, mode="same")
        radius = max(1, height // 4)
        cuts: list[int] = []
        for index in range(radius, width - radius):
            if column[index] == column[max(0, index - radius):index + radius + 1].min() and (not cuts or index - cuts[-1] > 2):
                cuts.append(index)
        edges = [0, *cuts, width]
        parts = []
        for start in range(len(edges)):
            for stop in range(start + 1, min(len(edges), start + self.split_max_parts + 1)):
                if start == 0 and stop == len(edges) - 1:
                    continue
                part = self._tight(mask, (x1 + edges[start], y1, x1 + edges[stop], y2))
                if part:
                    parts.append(part)
        return parts

    def _dedupe(self, boxes: set[Box]) -> list[Box]:
        ordered = sorted(boxes)
        if not ordered:
            return []
        array = np.asarray(ordered, dtype=float)
        area = (array[:, 2] - array[:, 0]) * (array[:, 3] - array[:, 1])
        alive = np.ones(len(array), dtype=bool)
        kept = []
        for index in range(len(array)):
            if not alive[index]:
                continue
            kept.append(ordered[index])
            overlap_x = np.clip(np.minimum(array[index, 2], array[:, 2]) - np.maximum(array[index, 0], array[:, 0]), 0, None)
            overlap_y = np.clip(np.minimum(array[index, 3], array[:, 3]) - np.maximum(array[index, 1], array[:, 1]), 0, None)
            intersection = overlap_x * overlap_y
            alive &= intersection / (area[index] + area - intersection) < self.dedupe_iou
        return kept

    def propose_boxes(self, gray: np.ndarray) -> list[Box]:
        """Return deduplicated candidate boxes in deterministic order."""
        height, width = gray.shape
        boxes: set[Box] = set()
        for mask in self._binarizations(gray):
            _, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
            components = sorted((int(x), int(y), int(x + w), int(y + h)) for x, y, w, h, _ in stats[1:]
                                if w * h >= self.min_area and h <= self.max_component_height * height)
            boxes.update(components)
            for component in components:
                if component[3] - component[1] >= self.split_min_height * height:
                    boxes.update(self._splits(mask, component))
            for index, first in enumerate(components):
                for second in components[index + 1:index + 1 + self.neighbours]:
                    if second[0] > first[2] + self.union_gap:
                        break
                    boxes.add((min(first[0], second[0]), min(first[1], second[1]), max(first[2], second[2]), max(first[3], second[3])))
        plausible = {box for box in boxes
                     if self.height_range[0] * height <= box[3] - box[1] <= self.height_range[1] * height
                     and 2 <= box[2] - box[0] <= self.max_width_ratio * width
                     and (box[3] - box[1]) / (box[2] - box[0]) <= self.max_tall_aspect
                     and (box[2] - box[0]) / (box[3] - box[1]) <= self.max_wide_aspect}
        kept = self._dedupe(plausible)
        if len(kept) > self.max_candidates:
            # Garde-fou de coût : conserver les plus hauts candidats, puis revenir à l'ordre spatial.
            kept = sorted(sorted(kept, key=lambda box: (box[1] - box[3], box))[:self.max_candidates])
        return kept

    def propose(self, plate_image: np.ndarray) -> list[CharImage]:
        """Return grayscale candidate crops with their boxes in the prepared plate frame."""
        if not isinstance(plate_image, np.ndarray) or plate_image.ndim not in (2, 3):
            raise ValueError("plate_image doit être un tableau NumPy 2D ou 3D")
        if plate_image.size == 0 or min(plate_image.shape[:2]) < 3:
            return []
        gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY) if plate_image.ndim == 3 else plate_image
        return [CharImage(image=gray[y1:y2, x1:x2].copy(), bbox=(x1, y1, x2, y2), line_index=0)
                for x1, y1, x2, y2 in self.propose_boxes(gray)]
