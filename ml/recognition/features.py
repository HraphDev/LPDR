"""HOG feature extraction with training/inference parameters from YAML."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import cv2
import numpy as np
from skimage.feature import hog

from src.core.types import CharImage


class HOGFeatureExtractor:
    """Resize segmented glyphs to a fixed size and compute HOG descriptors."""

    def __init__(self, config: Mapping[str, Any]) -> None:
        """Initialize the descriptor from the `features` config section."""
        self.normalization = config.get("normalization", {"enabled": False})
        self.image_size = tuple(int(value) for value in config["image_size"])
        hog_config = config["hog"]
        self.orientations = int(hog_config["orientations"])
        self.pixels_per_cell = tuple(int(value) for value in hog_config["pixels_per_cell"])
        self.cells_per_block = tuple(int(value) for value in hog_config["cells_per_block"])
        self.block_norm = str(hog_config["block_norm"])
        self.transform_sqrt = bool(hog_config["transform_sqrt"])
        self._validate_config()

    def _validate_config(self) -> None:
        """Check that the fixed image size supports the configured HOG grid."""
        if len(self.image_size) != 2 or any(value <= 0 for value in self.image_size):
            raise ValueError("image_size doit contenir deux entiers positifs")
        if self.orientations <= 0:
            raise ValueError("orientations doit être positif")
        if len(self.pixels_per_cell) != 2 or any(value <= 0 for value in self.pixels_per_cell):
            raise ValueError("pixels_per_cell doit contenir deux entiers positifs")
        if len(self.cells_per_block) != 2 or any(value <= 0 for value in self.cells_per_block):
            raise ValueError("cells_per_block doit contenir deux entiers positifs")
        if any(size // cell < block for size, cell, block in zip(self.image_size, self.pixels_per_cell, self.cells_per_block, strict=True)):
            raise ValueError("image_size trop petite pour la grille HOG configurée")

    def _normalize_glyph(self, image: np.ndarray) -> np.ndarray:
        """Centre le glyphe sans déformer son ratio, avec une marge de fond noir."""
        margin = float(self.normalization["margin_ratio"])
        if not 0 < margin < 0.5:
            raise ValueError("normalization.margin_ratio doit être dans ]0, 0.5[")
        image = image.copy()
        if image.min() != image.max():
            border = np.concatenate((image[0], image[-1], image[:, 0], image[:, -1]))
            if float(np.median(border)) > float(self.normalization["background_threshold"]):
                image = 255 - image
            _, image = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        width, height = self.image_size
        inner_width = max(1, round(width * (1 - 2 * margin)))
        inner_height = max(1, round(height * (1 - 2 * margin)))
        scale = min(inner_width / image.shape[1], inner_height / image.shape[0])
        glyph = cv2.resize(image, (max(1, round(image.shape[1] * scale)),
                                   max(1, round(image.shape[0] * scale))), interpolation=cv2.INTER_AREA)
        canvas = np.zeros((height, width), dtype=np.uint8)
        top, left = (height - glyph.shape[0]) // 2, (width - glyph.shape[1]) // 2
        canvas[top:top + glyph.shape[0], left:left + glyph.shape[1]] = glyph
        return canvas

    def extract(self, character: CharImage | np.ndarray) -> np.ndarray:
        """Return a one-dimensional finite HOG descriptor for one glyph."""
        image = character.image if isinstance(character, CharImage) else character
        if not isinstance(image, np.ndarray) or image.size == 0 or image.ndim not in (2, 3):
            raise ValueError("Le caractère doit être une image NumPy non vide")
        if image.ndim == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        if image.dtype != np.uint8:
            image = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        if self.normalization.get("enabled", False):
            image = self._normalize_glyph(image)
        resized = cv2.resize(image, self.image_size, interpolation=cv2.INTER_AREA)
        descriptor = hog(
            resized,
            orientations=self.orientations,
            pixels_per_cell=self.pixels_per_cell,
            cells_per_block=self.cells_per_block,
            block_norm=self.block_norm,
            transform_sqrt=self.transform_sqrt,
            feature_vector=True,
        )
        return np.asarray(descriptor, dtype=np.float32)

    def __call__(self, character: CharImage | np.ndarray) -> np.ndarray:
        """Allow the extractor to be passed as a callable to the recognizer."""
        return self.extract(character)


class CandidateFeatureExtractor(HOGFeatureExtractor):
    """HOG of a square-padded grayscale candidate plus its geometry relative to the plate.

    The crop is contrast-stretched and padded with its own background to a square, so the
    glyph keeps its aspect ratio. The four geometric values (width, height, vertical centre relative to the
    plate height, and height/width) let the SVM reject fragments, separators and frames.
    """

    def extract_candidate(self, character: CharImage, plate_height: int) -> np.ndarray:
        """Return HOG + geometry for one candidate crop of a plate of `plate_height` pixels."""
        image = character.image
        if not isinstance(image, np.ndarray) or image.size == 0 or plate_height <= 0:
            raise ValueError("Candidat vide ou hauteur de plaque invalide")
        if image.ndim == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        crop = cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        side = max(crop.shape)
        background = int(np.median(np.r_[crop[0], crop[-1]]))
        canvas = np.full((side, side), background, dtype=np.uint8)
        top, left = (side - crop.shape[0]) // 2, (side - crop.shape[1]) // 2
        canvas[top:top + crop.shape[0], left:left + crop.shape[1]] = crop
        resized = cv2.resize(canvas, self.image_size, interpolation=cv2.INTER_AREA)
        descriptor = hog(resized, orientations=self.orientations, pixels_per_cell=self.pixels_per_cell,
                         cells_per_block=self.cells_per_block, block_norm=self.block_norm,
                         transform_sqrt=self.transform_sqrt, feature_vector=True)
        x1, y1, x2, y2 = character.bbox
        geometry = [(x2 - x1) / plate_height, (y2 - y1) / plate_height, (y1 + y2) / 2 / plate_height, (y2 - y1) / (x2 - x1)]
        return np.asarray(np.r_[descriptor, geometry], dtype=np.float32)
