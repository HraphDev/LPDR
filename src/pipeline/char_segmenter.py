"""Segment character-shaped components from one- or two-line plate crops."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import cv2
import numpy as np

from ml.preprocessing.rectification import rectify_with_transform
from src.core.types import CharImage


class CharSegmenter:
    """Find plausible character components and return them in spatial reading rows."""

    def __init__(self, config: Mapping[str, Any]) -> None:
        """Initialize thresholds from the recognition YAML section."""
        self.block_size = int(config["adaptive_block_size"])
        self.block_height_ratio = float(config.get("adaptive_block_height_ratio", 0.0))
        self.detached_marks = dict(config.get("detached_marks", {"enabled": False}))
        self.projection = dict(config.get("projection", {"enabled": False}))
        self.refinement = dict(config.get("refinement", {"enabled": False}))
        self.line_grouping = dict(config.get("line_grouping", {"enabled": False}))
        self.adaptive_c = float(config["adaptive_c"])
        self.min_height_ratio = float(config["min_character_height_ratio"])
        self.max_height_ratio = float(config["max_character_height_ratio"])
        self.min_width_ratio = float(config["min_character_width_ratio"])
        self.max_width_ratio = float(config["max_character_width_ratio"])
        self.min_area_ratio = float(config["min_character_area_ratio"])
        self.line_tolerance_ratio = float(config["line_center_tolerance_ratio"])
        self.single_line_min_aspect_ratio = float(config["single_line_min_aspect_ratio"])
        self.min_input_height = int(config["min_input_height"])
        self.separator_position_range = tuple(float(value) for value in config["separator_position_range"])
        self.separator_aspect_ratio = float(config["separator_aspect_ratio"])
        self.separator_min_candidates = int(config["separator_min_candidates"])
        self.separator_min_remaining = int(config["separator_min_remaining"])
        self.separator_height_factor = float(config["separator_height_factor"])
        self._validate_config()

    def _validate_config(self) -> None:
        """Reject invalid segmentation thresholds at construction time."""
        if self.separator_min_remaining < 1 or self.separator_min_candidates <= self.separator_min_remaining:
            raise ValueError("Comptes du filtre de séparateurs invalides")
        if self.min_input_height < 0 or self.separator_aspect_ratio <= 0 or self.separator_height_factor <= 1:
            raise ValueError("Paramètres de redimensionnement/séparateur invalides")
        if len(self.separator_position_range) != 2 or not 0 <= self.separator_position_range[0] < self.separator_position_range[1] <= 1:
            raise ValueError("Plage de position du séparateur invalide")
        if not 0 <= self.block_height_ratio <= 1:
            raise ValueError("adaptive_block_height_ratio doit être dans [0, 1]")
        if self.detached_marks.get("enabled"):
            for name in ("max_mark_height_ratio", "max_vertical_gap_ratio", "min_horizontal_overlap"):
                if not 0 < float(self.detached_marks[name]) <= 1:
                    raise ValueError(f"Paramètre de diacritique invalide : {name}")
        if self.projection.get("enabled"):
            for name in ("block_height_ratio", "row_smoothing_ratio", "row_activation_ratio",
                         "band_margin_ratio", "max_foreground_ratio", "min_component_height_ratio",
                         "max_component_height_ratio", "min_component_width_ratio",
                         "max_component_width_ratio", "min_component_area_ratio"):
                if not 0 < float(self.projection[name]) <= 1:
                    raise ValueError(f"Paramètre de projection invalide : {name}")
            if not 1 <= int(self.projection["min_line_characters"]) <= int(self.projection["max_line_characters"]):
                raise ValueError("Comptes de projection invalides")
        if self.line_grouping.get("enabled"):
            for name in ("min_height_ratio", "max_height_ratio", "min_width_ratio", "max_width_ratio",
                         "minimum_pair_width_ratio", "baseline_tolerance", "min_relative_height",
                         "max_relative_height", "mark_height_fraction", "mark_gap_fraction", "mark_overlap"):
                if float(self.line_grouping[name]) <= 0:
                    raise ValueError(f"Paramètre de ligne invalide : {name}")
            if (int(self.line_grouping["max_candidates"]) < 2
                    or not 1 <= int(self.line_grouping["min_characters"]) <= int(self.line_grouping["max_characters"]) <= int(self.line_grouping["max_raw_characters"])
                    or not 0 < float(self.line_grouping["maximum_angle"]) < 90
                    or float(self.line_grouping["separator_aspect_ratio"]) <= 0
                    or float(self.line_grouping["minimum_mark_area"]) <= 0):
                raise ValueError("Contraintes de ligne invalides")
        if self.block_size < 3 or self.block_size % 2 == 0:
            raise ValueError("adaptive_block_size doit être impair et supérieur ou égal à 3")
        if not 0 <= self.min_height_ratio <= self.max_height_ratio <= 1:
            raise ValueError("Ratios de hauteur des caractères invalides")
        if not 0 <= self.min_width_ratio <= self.max_width_ratio <= 1:
            raise ValueError("Ratios de largeur des caractères invalides")
        if not 0 <= self.min_area_ratio <= 1 or not 0 <= self.line_tolerance_ratio <= 1:
            raise ValueError("Ratios de segmentation invalides")
        if self.single_line_min_aspect_ratio <= 0:
            raise ValueError("single_line_min_aspect_ratio doit être positif")

    def _candidate_boxes(self, mask: np.ndarray) -> list[tuple[int, int, int, int]]:
        """Return bounding boxes whose size ratios resemble characters."""
        height, width = mask.shape[:2]
        boxes: list[tuple[int, int, int, int]] = []
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            x, y, box_width, box_height = cv2.boundingRect(contour)
            width_ratio = box_width / width
            height_ratio = box_height / height
            area_ratio = (box_width * box_height) / (width * height)
            if (
                self.min_width_ratio <= width_ratio <= self.max_width_ratio
                and self.min_height_ratio <= height_ratio <= self.max_height_ratio
                and area_ratio >= self.min_area_ratio
            ):
                boxes.append((x, y, x + box_width, y + box_height))
        return boxes

    def _remove_separators(
        self, boxes: list[tuple[int, int, int, int]], width: int,
    ) -> list[tuple[int, int, int, int]]:
        """Filtre conservateur : conserver les cas ambigus et les comptes déjà plausibles."""
        if len(boxes) < self.separator_min_candidates:
            return boxes
        median_height = float(np.median([box[3] - box[1] for box in boxes]))
        filtered = [box for box in boxes if not (
            self.separator_position_range[0] <= (box[0] + box[2]) / (2 * width) <= self.separator_position_range[1]
            and (box[3] - box[1]) / (box[2] - box[0]) >= self.separator_aspect_ratio
            and box[3] - box[1] > median_height * self.separator_height_factor
        )]
        return filtered if len(filtered) >= self.separator_min_remaining else boxes

    def _threshold_candidates(self, gray: np.ndarray) -> tuple[np.ndarray, list[tuple[int, int, int, int]]]:
        """Choose the foreground polarity producing the most plausible components."""
        if self.line_grouping.get("enabled"):
            return self._line_candidates(gray)
        if self.projection.get("enabled"):
            return self._projection_candidates(gray)
        height, width = gray.shape[:2]
        target_block = max(self.block_size, round(height * self.block_height_ratio) | 1)
        block_size = min(target_block, min(height, width) if min(height, width) % 2 else min(height, width) - 1)
        if block_size < 3:
            return np.zeros_like(gray), []
        candidates: list[tuple[np.ndarray, list[tuple[int, int, int, int]]]] = []
        for threshold_type in (cv2.THRESH_BINARY_INV, cv2.THRESH_BINARY):
            mask = cv2.adaptiveThreshold(
                gray,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                threshold_type,
                block_size,
                self.adaptive_c,
            )
            candidates.append((mask, self._candidate_boxes(mask)))
        # Choisir la polarité AVANT le filtre : retirer une barre ne doit jamais
        # faire basculer vers les composantes du fond et remplacer les glyphes.
        mask, boxes = max(candidates, key=lambda candidate: len(candidate[1]))
        boxes = self._remove_separators(boxes, width)
        return mask, self._merge_detached_marks(mask, boxes)

    def _line_candidates(self, gray: np.ndarray) -> tuple[np.ndarray, list[tuple[int, int, int, int]]]:
        """Regrouper les corps de caractères par une ligne de base, même inclinée."""
        height, width = gray.shape
        settings = self.line_grouping
        if min(height, width) < 3 or gray.min() == gray.max():
            return np.zeros_like(gray), []
        limit = min(height, width)
        block = min(self.block_size, limit if limit % 2 else limit - 1)
        choices = []
        for polarity in (cv2.THRESH_BINARY_INV, cv2.THRESH_BINARY):
            masks = [cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, polarity, block, self.adaptive_c),
                     cv2.threshold(gray, 0, 255, polarity + cv2.THRESH_OTSU)[1]]
            for mask in masks:
                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                all_boxes = [cv2.boundingRect(contour) for contour in contours]
                bodies = [(x, y, x + w, y + h) for x, y, w, h in all_boxes
                          if float(settings["min_height_ratio"]) <= h / height <= float(settings["max_height_ratio"])
                          and float(settings["min_width_ratio"]) <= w / width <= float(settings["max_width_ratio"])]
                bodies.sort(key=lambda b: (b[2] - b[0]) * (b[3] - b[1]), reverse=True)
                bodies = bodies[:int(settings["max_candidates"])]
                if len(bodies) < int(settings["min_characters"]):
                    continue
                array = np.asarray(bodies, dtype=float)
                centers = (array[:, 0] + array[:, 2]) / 2
                heights = array[:, 3] - array[:, 1]
                seen = set()
                for first in range(len(bodies)):
                    for second in range(first + 1, len(bodies)):
                        delta_x = centers[second] - centers[first]
                        if abs(delta_x) < width * float(settings["minimum_pair_width_ratio"]):
                            continue
                        slope = (array[second, 3] - array[first, 3]) / delta_x
                        if abs(np.degrees(np.arctan(slope))) > float(settings["maximum_angle"]):
                            continue
                        scale = (heights[first] + heights[second]) / 2
                        expected = array[first, 3] + slope * (centers - centers[first])
                        selected = np.flatnonzero(
                            (np.abs(array[:, 3] - expected) <= scale * float(settings["baseline_tolerance"]))
                            & (heights >= scale * float(settings["min_relative_height"]))
                            & (heights <= scale * float(settings["max_relative_height"])))
                        key = tuple(map(int, selected))
                        if key in seen or not int(settings["min_characters"]) <= len(selected) <= int(settings["max_raw_characters"]):
                            continue
                        seen.add(key)
                        group = [bodies[index] for index in selected]
                        median_height = float(np.median([b[3] - b[1] for b in group]))
                        # Points/hamzas : proximité relative au corps, pas à toute l'image.
                        for x, y, w, h in all_boxes:
                            if h > median_height * float(settings["mark_height_fraction"]) or w * h < float(settings["minimum_mark_area"]):
                                continue
                            matches = []
                            for index, (left, top, right, bottom) in enumerate(group):
                                if not self.separator_position_range[0] <= (left + right) / (2 * width) <= self.separator_position_range[1]:
                                    continue
                                overlap = max(0, min(right, x + w) - max(left, x)) / min(right - left, w)
                                gap = max(top - y - h, y - bottom, 0)
                                if ((y + h <= top or y >= bottom) and overlap >= float(settings["mark_overlap"])
                                        and gap <= median_height * float(settings["mark_gap_fraction"])):
                                    matches.append((gap, index))
                            if matches:
                                _, index = min(matches)
                                left, top, right, bottom = group[index]
                                group[index] = (min(left, x), min(top, y), max(right, x + w), max(bottom, y + h))
                        group = [b for b in group if not (
                            self.separator_position_range[0] <= (b[0] + b[2]) / (2 * width) <= self.separator_position_range[1]
                            and (b[3] - b[1]) / (b[2] - b[0]) >= float(settings["separator_aspect_ratio"]))]
                        if not group:
                            continue
                        group.sort(key=lambda b: b[0])
                        count = len(group)
                        plausible = int(settings["min_characters"]) <= count <= int(settings["max_characters"])
                        gaps = np.diff([(b[0] + b[2]) / 2 for b in group])
                        uniformity = float(gaps.mean() / (gaps.mean() + gaps.std())) if len(gaps) else 0.0
                        span = (max(b[2] for b in group) - min(b[0] for b in group)) / width
                        geometry_score = median_height * uniformity * np.sqrt(count) * span
                        choices.append(((plausible, geometry_score, count), mask, group))
        if not choices:
            return np.zeros_like(gray), []
        _, mask, boxes = max(choices, key=lambda choice: choice[0])
        return mask, boxes

    def _projection_candidates(self, gray: np.ndarray) -> tuple[np.ndarray, list[tuple[int, int, int, int]]]:
        """Chercher une bande de texte puis filtrer relativement à sa hauteur."""
        height, width = gray.shape
        settings = self.projection
        if min(height, width) < 3 or gray.min() == gray.max():
            return np.zeros_like(gray), []
        limit = min(height, width)
        block = min(max(3, round(height * float(settings["block_height_ratio"])) | 1), limit if limit % 2 else limit - 1)
        smoothing = max(1, round(height * float(settings["row_smoothing_ratio"])))
        choices = []
        for polarity in (cv2.THRESH_BINARY_INV, cv2.THRESH_BINARY):
            masks = [cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, polarity, block, self.adaptive_c),
                     cv2.threshold(gray, 0, 255, polarity + cv2.THRESH_OTSU)[1]]
            for mask in masks:
                density = (mask > 0).mean(axis=1)
                density[density > float(settings["max_foreground_ratio"])] = 0
                smooth = np.convolve(density, np.ones(smoothing) / smoothing, mode="same")
                if not smooth.max():
                    continue
                active = smooth >= smooth.max() * float(settings["row_activation_ratio"])
                edges = np.diff(np.r_[False, active, False].astype(int))
                for start, end in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1), strict=True):
                    margin = round((end - start) * float(settings["band_margin_ratio"]))
                    top, bottom = max(0, int(start) - margin), min(height, int(end) + margin)
                    band_height = bottom - top
                    if band_height < 3:
                        continue
                    contours, _ = cv2.findContours(mask[top:bottom], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    boxes = []
                    for contour in contours:
                        x, y, w, h = cv2.boundingRect(contour)
                        if (float(settings["min_component_height_ratio"]) <= h / band_height <= float(settings["max_component_height_ratio"])
                                and float(settings["min_component_width_ratio"]) <= w / width <= float(settings["max_component_width_ratio"])
                                and w * h / (width * band_height) >= float(settings["min_component_area_ratio"])):
                            boxes.append((x, y + top, x + w, y + h + top))
                    if not boxes:
                        continue
                    # Éliminer seulement les barres très fines dans la zone des séparateurs.
                    boxes = [b for b in boxes if not (
                        self.separator_position_range[0] <= (b[0] + b[2]) / (2 * width) <= self.separator_position_range[1]
                        and (b[3] - b[1]) / (b[2] - b[0]) >= float(settings["separator_aspect_ratio"]))]
                    if not boxes:
                        continue
                    count = len(boxes)
                    plausible = int(settings["min_line_characters"]) <= count <= int(settings["max_line_characters"])
                    heights = np.asarray([b[3] - b[1] for b in boxes], dtype=float)
                    uniformity = float(heights.mean() / (heights.mean() + heights.std()))
                    score = (plausible, min(count, int(settings["max_line_characters"])), uniformity, band_height)
                    choices.append((score, mask, boxes))
        if not choices:
            return np.zeros_like(gray), []
        _, mask, boxes = max(choices, key=lambda choice: choice[0])
        return mask, boxes

    def _merge_detached_marks(
        self, mask: np.ndarray, boxes: list[tuple[int, int, int, int]],
    ) -> list[tuple[int, int, int, int]]:
        """Rattacher les petits points/hamzas au corps le plus proche, sans couper de glyphe."""
        if not self.detached_marks.get("enabled") or not boxes:
            return boxes
        height = mask.shape[0]
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        merged = list(boxes)
        for contour in contours:
            x, y, width, mark_height = cv2.boundingRect(contour)
            mark = (x, y, x + width, y + mark_height)
            if mark in boxes or mark_height > height * float(self.detached_marks["max_mark_height_ratio"]):
                continue
            matches = []
            for index, (left, top, right, bottom) in enumerate(boxes):
                overlap = max(0, min(right, x + width) - max(left, x)) / min(right - left, width)
                gap = max(top - y - mark_height, y - bottom, 0)
                separated = y + mark_height <= top or y >= bottom
                if (separated and overlap >= float(self.detached_marks["min_horizontal_overlap"])
                        and gap <= height * float(self.detached_marks["max_vertical_gap_ratio"])):
                    matches.append((gap, index))
            if matches:
                _, index = min(matches)
                left, top, right, bottom = merged[index]
                merged[index] = (min(left, x), min(top, y), max(right, x + width), max(bottom, y + mark_height))
        return merged

    def _assign_lines(
        self,
        boxes: list[tuple[int, int, int, int]],
        plate_height: int,
        plate_width: int,
    ) -> list[tuple[int, tuple[int, int, int, int]]]:
        """Cluster boxes by vertical center and sort rows top-to-bottom."""
        if plate_width / plate_height >= self.single_line_min_aspect_ratio:
            return [(0, box) for box in sorted(boxes, key=lambda item: item[0])]

        ordered = sorted(boxes, key=lambda box: (box[1] + box[3]) / 2)
        line_centers: list[float] = []
        line_boxes: list[list[tuple[int, int, int, int]]] = []
        tolerance = plate_height * self.line_tolerance_ratio
        for box in ordered:
            center_y = (box[1] + box[3]) / 2
            if not line_centers or abs(center_y - line_centers[-1]) > tolerance:
                line_centers.append(center_y)
                line_boxes.append([box])
            else:
                line_boxes[-1].append(box)
                line_centers[-1] = sum((item[1] + item[3]) / 2 for item in line_boxes[-1]) / len(line_boxes[-1])
        result: list[tuple[int, tuple[int, int, int, int]]] = []
        for line_index, row in enumerate(line_boxes):
            result.extend((line_index, box) for box in sorted(row, key=lambda item: item[0]))
        return result

    def segment(self, plate_image: np.ndarray) -> list[CharImage]:
        """Return segmented glyph images; return an empty list if none are plausible."""
        if not isinstance(plate_image, np.ndarray) or plate_image.ndim not in (2, 3):
            raise ValueError("plate_image doit être un tableau NumPy 2D ou 3D")
        if plate_image.size == 0:
            return []
        original_height, original_width = plate_image.shape[:2]
        scale = max(1.0, self.min_input_height / original_height)
        if scale > 1:
            plate_image = cv2.resize(plate_image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        if self.refinement.get("enabled"):
            plate_image, transform = rectify_with_transform(plate_image, **self.refinement)
            inverse = np.linalg.inv(transform)
        else:
            inverse = np.eye(3, dtype=np.float32)
        gray = cv2.cvtColor(plate_image, cv2.COLOR_BGR2GRAY) if plate_image.ndim == 3 else plate_image
        mask, boxes = self._threshold_candidates(gray)
        if not boxes:
            return []
        height = plate_image.shape[0]
        segments = []
        for line_index, (x1, y1, x2, y2) in self._assign_lines(
            boxes,
            height,
            plate_image.shape[1],
        ):
            points = np.array([[[x1, y1], [x2, y1], [x2, y2], [x1, y2]]], dtype=np.float32)
            restored = cv2.perspectiveTransform(points, inverse)[0] / scale
            left, top = np.floor(restored.min(axis=0)).astype(int)
            right, bottom = np.ceil(restored.max(axis=0)).astype(int)
            bbox = (max(0, min(original_width - 1, int(left))), max(0, min(original_height - 1, int(top))),
                    max(1, min(original_width, int(right))), max(1, min(original_height, int(bottom))))
            if bbox[0] >= bbox[2] or bbox[1] >= bbox[3]:
                continue
            segments.append(
                CharImage(
                    image=mask[y1:y2, x1:x2].copy(),
                    bbox=bbox,
                    line_index=line_index,
                )
            )
        return segments
