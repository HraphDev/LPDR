"""Choose one left-to-right path of character candidates that fits an approved plate structure."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

Box = tuple[int, int, int, int]


@dataclass(frozen=True)
class LatticePath:
    """Selected candidate indices, their class codes and per-character probabilities."""

    indices: list[int]
    labels: list[str]
    probabilities: list[float]
    score: float


class LatticeDecoder:
    """Dynamic programming over overlapping OpenCV candidates scored by the SVM.

    States follow the validated structure only (serial digits, one letter, province digits).
    Geometric constraints keep consecutive digits on one line with similar heights; the
    letter may differ in height and is allowed a wider gap because separators surround it.
    """

    def __init__(self, formats: Sequence[Mapping[str, Any]], config: Mapping[str, Any]) -> None:
        """Keep validated single-line rules that declare a structure."""
        self.structures = [dict(rule["structure"]) for rule in formats
                           if rule.get("validated") is True and int(rule.get("line_count", 0)) == 1 and rule.get("structure")]
        if not self.structures:
            raise ValueError("Aucune structure de plaque validée pour le décodage")
        self.max_overlap = float(config["max_overlap_ratio"])
        self.max_gap = float(config["max_gap_height_ratio"])
        self.letter_gap = float(config["letter_gap_height_ratio"])
        self.height_range = tuple(float(value) for value in config["digit_height_ratio_range"])
        self.center_tolerance = float(config["center_tolerance_ratio"])
        self.max_digit_height_spread = float(config["max_digit_height_spread"])
        self.min_probability = float(config["min_candidate_probability"])
        self.character_bonus = float(config.get("character_bonus", 0.0))
        self.unexplained_overlap = float(config.get("unexplained_max_horizontal_overlap", 0.3))
        self.unexplained_height = float(config.get("unexplained_min_relative_height", 0.6))
        if not (0 <= self.max_overlap < 1 and self.max_gap > 0 and self.letter_gap >= self.max_gap
                and 0 < self.height_range[0] <= 1 <= self.height_range[1] and self.center_tolerance > 0
                and self.max_digit_height_spread >= 1 and 0 < self.min_probability < 1):
            raise ValueError("Paramètres du décodeur en treillis invalides")

    def _link_matrices(self, boxes: list[Box], plate_height: float) -> tuple[np.ndarray, np.ndarray]:
        """Vectorised `_linked` for every ordered pair: [first, second] → may follow."""
        array = np.asarray(boxes, dtype=float).reshape(-1, 4)
        left, top, right, bottom = array.T
        width, height = right - left, bottom - top
        min_width = np.minimum(width[:, None], width[None, :])
        ordered = (left[None, :] >= right[:, None] - self.max_overlap * min_width) & (left[None, :] > left[:, None])
        gap = left[None, :] - right[:, None]
        around = ordered & (gap <= self.letter_gap * plate_height)
        ratio = height[None, :] / height[:, None]
        offset = np.abs((top[:, None] + bottom[:, None]) - (top[None, :] + bottom[None, :])) / 2
        normal = (ordered & (gap <= self.max_gap * plate_height)
                  & (ratio >= self.height_range[0]) & (ratio <= self.height_range[1])
                  & (offset <= self.center_tolerance * np.maximum(height[:, None], height[None, :])))
        return normal, around

    def _linked(self, first: Box, second: Box, plate_height: float, around_letter: bool) -> bool:
        """Return whether `second` may follow `first` in reading order."""
        width = min(first[2] - first[0], second[2] - second[0])
        if second[0] < first[2] - self.max_overlap * width or second[0] <= first[0]:
            return False
        gap = second[0] - first[2]
        if gap > (self.letter_gap if around_letter else self.max_gap) * plate_height:
            return False
        if around_letter:
            return True
        first_height, second_height = first[3] - first[1], second[3] - second[1]
        if not self.height_range[0] <= second_height / first_height <= self.height_range[1]:
            return False
        offset = abs((first[1] + first[3]) - (second[1] + second[3])) / 2
        return offset <= self.center_tolerance * max(first_height, second_height)

    def decode(self, boxes: Sequence[Box], probabilities: np.ndarray, classes: Sequence[str],
               plate_height: int) -> LatticePath | None:
        """Return the best structured path, or None when no admissible path exists."""
        probabilities = np.asarray(probabilities, dtype=float)
        classes = [str(code) for code in classes]
        if probabilities.shape != (len(boxes), len(classes)) or not np.isfinite(probabilities).all():
            raise ValueError("Probabilités incompatibles avec les candidats")
        if not len(boxes) or plate_height <= 0:
            return None
        best: LatticePath | None = None
        for structure in self.structures:
            path = self._decode_structure(list(boxes), probabilities, classes, float(plate_height), structure)
            if path is not None and (best is None or path.score > best.score):
                best = path
        return best

    def _decode_structure(self, boxes: list[Box], probabilities: np.ndarray, classes: list[str],
                          plate_height: float, structure: Mapping[str, Any]) -> LatticePath | None:
        index_by_class = {code: index for index, code in enumerate(classes)}
        digits = [index_by_class[str(code)] for code in structure["digit_codes"] if str(code) in index_by_class]
        letters = [index_by_class[str(code)] for code in structure["letter_codes"] if str(code) in index_by_class]
        if not digits or not letters:
            return None
        serial_min, serial_max = map(int, structure["serial_length_range"])
        province_min, province_max = map(int, structure["province_length_range"])
        order = sorted(range(len(boxes)), key=lambda index: (boxes[index][0], boxes[index][2]))
        ordered = [boxes[index] for index in order]
        probs = probabilities[order]
        epsilon = 1e-6
        digit_choice = np.asarray(digits)[probs[:, digits].argmax(axis=1)]
        letter_choice = np.asarray(letters)[probs[:, letters].argmax(axis=1)]
        rows = np.arange(len(ordered))
        digit_p = probs[rows, digit_choice]
        letter_p = probs[rows, letter_choice]
        # Log-rapport de cotes : un candidat n'augmente le score que s'il est plus probable qu'improbable.
        digit_gain = np.log(digit_p + epsilon) - np.log(1 - digit_p + epsilon) + self.character_bonus
        letter_gain = np.log(letter_p + epsilon) - np.log(1 - letter_p + epsilon) + self.character_bonus
        # Un candidat improbable ne peut jamais combler une position : pas de lettre ou chiffre inventé.
        digit_gain[digit_p < self.min_probability] = -np.inf
        letter_gain[letter_p < self.min_probability] = -np.inf
        states = ([("serial", count) for count in range(1, serial_max + 1)] + [("letter", 1)]
                  + [("province", count) for count in range(1, province_max + 1)])
        state_index = {state: index for index, state in enumerate(states)}
        count = len(ordered)
        score = np.full((count, len(states)), -np.inf)
        back: dict[tuple[int, int], tuple[int, int]] = {}
        normal, around = self._link_matrices(ordered, plate_height)
        transitions = [(state_index[("serial", c)], state_index[("serial", c + 1)], digit_gain, normal) for c in range(1, serial_max)]
        transitions += [(state_index[("serial", c)], state_index[("letter", 1)], letter_gain, around) for c in range(serial_min, serial_max + 1)]
        transitions.append((state_index[("letter", 1)], state_index[("province", 1)], digit_gain, around))
        transitions += [(state_index[("province", c)], state_index[("province", c + 1)], digit_gain, normal) for c in range(1, province_max)]
        for current in range(count):
            score[current, state_index[("serial", 1)]] = digit_gain[current]
            if not current:
                continue
            for source, target, gain, links in transitions:
                if gain[current] == -np.inf:
                    continue
                previous = np.where(links[:current, current], score[:current, source], -np.inf)
                best_previous = int(np.argmax(previous))
                value = previous[best_previous] + gain[current]
                if value > score[current, target]:
                    score[current, target] = value
                    back[(current, target)] = (best_previous, source)
        finals = sorted(((score[i, state_index[("province", count)]], i, state_index[("province", count)])
                         for i in range(len(ordered)) for count in range(province_min, province_max + 1)
                         if score[i, state_index[("province", count)]] > -np.inf), reverse=True)
        for total, node, state in finals:
            path = [(node, state)]
            while (node, state) in back:
                node, state = back[(node, state)]
                path.append((node, state))
            path.reverse()
            digit_heights = [ordered[i][3] - ordered[i][1] for i, s in path if states[s][0] != "letter"]
            if max(digit_heights) / min(digit_heights) > self.max_digit_height_spread:
                continue
            chosen = [int(letter_choice[i] if states[s][0] == "letter" else digit_choice[i]) for i, s in path]
            return LatticePath(indices=[order[i] for i, _ in path], labels=[classes[k] for k in chosen],
                               probabilities=[float(probs[i, k]) for (i, _), k in zip(path, chosen, strict=True)],
                               score=float(total))
        return None

    def unexplained_character_probability(self, boxes: Sequence[Box], probabilities: np.ndarray, classes: Sequence[str],
                                          path: LatticePath) -> float:
        """Highest character probability among tall candidates that the path leaves unexplained.

        A candidate is unexplained when it overlaps no selected box horizontally by more than
        `unexplained_max_horizontal_overlap` of its width and is at least
        `unexplained_min_relative_height` of the median selected height. A strong one usually
        means the path skipped a character, so the reading must not be trusted.
        """
        classes = [str(code) for code in classes]
        if "reject" not in classes or not path.indices:
            return 0.0
        character = 1 - np.asarray(probabilities, dtype=float)[:, classes.index("reject")]
        selected = np.asarray([boxes[index] for index in path.indices], dtype=float)
        median_height = float(np.median(selected[:, 3] - selected[:, 1]))
        worst = 0.0
        for index, box in enumerate(boxes):
            width, height = box[2] - box[0], box[3] - box[1]
            if index in path.indices or height < self.unexplained_height * median_height:
                continue
            overlap = np.clip(np.minimum(box[2], selected[:, 2]) - np.maximum(box[0], selected[:, 0]), 0, None) / width
            if overlap.max() <= self.unexplained_overlap:
                worst = max(worst, float(character[index]))
        return worst

    def align(self, boxes: Sequence[Box], probabilities: np.ndarray, classes: Sequence[str], codes: Sequence[str],
              plate_height: int, letter_positions: Sequence[int] = ()) -> LatticePath | None:
        """Place a known reading on the candidates (annotation tool, never a recognizer).

        Returns the left-to-right candidate path maximising the sum of log P(code) under the
        same geometric links as `decode`; positions listed in `letter_positions` and their
        successors use the relaxed letter gap. No character is added, removed or changed.
        """
        classes = [str(code) for code in classes]
        probabilities = np.asarray(probabilities, dtype=float)
        if not len(boxes) or not codes or any(str(code) not in classes for code in codes):
            return None
        order = sorted(range(len(boxes)), key=lambda index: (boxes[index][0], boxes[index][2]))
        ordered = [boxes[index] for index in order]
        probs = probabilities[order]
        normal, around = self._link_matrices(ordered, float(plate_height))
        columns = [classes.index(str(code)) for code in codes]
        gain = np.log(probs[:, columns] + 1e-9)
        count, length = len(ordered), len(codes)
        score = np.full((count, length), -np.inf)
        back = np.full((count, length), -1, dtype=int)
        score[:, 0] = gain[:, 0]
        letters = set(letter_positions)
        for position in range(1, length):
            links = around if (position in letters or position - 1 in letters) else normal
            for current in range(count):
                previous = np.where(links[:current, current], score[:current, position - 1], -np.inf)
                if not len(previous):
                    continue
                best = int(np.argmax(previous))
                if previous[best] > -np.inf:
                    score[current, position] = previous[best] + gain[current, position]
                    back[current, position] = best
        end = int(np.argmax(score[:, -1]))
        if score[end, -1] == -np.inf:
            return None
        path = [end]
        for position in range(length - 1, 0, -1):
            path.append(int(back[path[-1], position]))
        path.reverse()
        return LatticePath(indices=[order[i] for i in path], labels=[str(code) for code in codes],
                           probabilities=[float(probs[i, c]) for i, c in zip(path, columns, strict=True)],
                           score=float(score[end, -1]))
