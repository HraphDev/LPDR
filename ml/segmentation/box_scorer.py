"""Note PyTorch des boîtes candidates : « vrai caractère » ou non, sans jamais dire lequel.

Décision d'équipe du 2026-12-21 : PyTorch (MPS) est autorisé pour la segmentation seulement. Ce module ne
classe aucun caractère ; la classe reste donnée par le SVM HOG. Chaque candidat est vu dans une fenêtre de
contexte de la plaque préparée (canal image) avec un canal masque qui indique la boîte.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import cv2
import numpy as np
import torch
from torch import nn


def resize_plate(gray: np.ndarray, height: int) -> tuple[np.ndarray, float]:
    """Redimensionne la plaque préparée à `height` pixels de haut ; renvoie l'image et l'échelle."""
    if gray.ndim == 3:
        gray = cv2.cvtColor(gray, cv2.COLOR_BGR2GRAY)
    scale = height / gray.shape[0]
    width = max(1, round(gray.shape[1] * scale))
    return cv2.resize(gray, (width, height), interpolation=cv2.INTER_AREA), scale


def windows(plate: np.ndarray, scale: float, boxes: np.ndarray, width: int) -> np.ndarray:
    """Fenêtres (N, 2, H, width) en float32 : image normalisée et masque de la boîte, centrées sur chaque boîte."""
    height = plate.shape[0]
    half = width // 2
    padded = np.pad(plate, ((0, 0), (half, half + 1)), mode="edge").astype(np.float32) / 255.0
    boxes = np.asarray(boxes, dtype=np.float32).reshape(-1, 4) * scale
    out = np.zeros((len(boxes), 2, height, width), dtype=np.float32)
    for row, (x0, y0, x1, y1) in enumerate(boxes):
        center = int(round((x0 + x1) / 2))
        out[row, 0] = padded[:, center:center + width]
        left = int(np.clip(np.floor(x0) - center + half, 0, width))
        right = int(np.clip(np.ceil(x1) - center + half, left + 1, width))
        top, bottom = int(np.clip(np.floor(y0), 0, height - 1)), int(np.clip(np.ceil(y1), 1, height))
        out[row, 1, top:max(top + 1, bottom), left:right] = 1.0
    out[:, 0] = (out[:, 0] - out[:, 0].mean(axis=(1, 2), keepdims=True)) / (out[:, 0].std(axis=(1, 2), keepdims=True) + 1e-3)
    return out


class BoxScorerNet(nn.Module):
    """Petit réseau convolutif : fenêtre (2, H, W) → logit « la boîte est un caractère »."""

    def __init__(self, channels: Sequence[int] = (32, 64, 96)) -> None:
        super().__init__()
        layers: list[nn.Module] = []
        previous = 2
        for size in channels:
            layers += [nn.Conv2d(previous, size, 3, padding=1), nn.BatchNorm2d(size), nn.ReLU(inplace=True),
                       nn.Conv2d(size, size, 3, padding=1), nn.BatchNorm2d(size), nn.ReLU(inplace=True), nn.MaxPool2d(2)]
            previous = size
        self.features = nn.Sequential(*layers)
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.2), nn.Linear(previous, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.features(x)).squeeze(1)


def device() -> torch.device:
    """MPS sur Mac Apple Silicon, sinon CPU."""
    return torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def train(items: Sequence[Mapping[str, Any]], settings: Mapping[str, Any], seed: int,
          target: torch.device | None = None) -> BoxScorerNet:
    """Entraîne sur des plaques `{'plate', 'scale', 'boxes', 'labels'}` ; négatifs rééchantillonnés à chaque époque."""
    target = target or device()
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    model = BoxScorerNet(settings.get("channels", (32, 64, 96))).to(target)
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(settings["learning_rate"]), weight_decay=1e-4)
    epochs, batch, width = int(settings["epochs"]), int(settings["batch_size"]), int(settings["window_width"])
    negatives = int(settings["negatives_per_plate"])
    per_epoch = sum(int((np.asarray(i["labels"]) > 0.5).sum()) + min(int((np.asarray(i["labels"]) <= 0.5).sum()), negatives)
                    for i in items)
    scheduler = torch.optim.lr_scheduler.OneCycleLR(optimizer, float(settings["learning_rate"]),
                                                    total_steps=epochs * max(1, -(-per_epoch // batch)))
    for _ in range(epochs):
        xs, ys = [], []
        for item in items:
            labels = np.asarray(item["labels"], dtype=np.float32)
            positive, negative = np.flatnonzero(labels > 0.5), np.flatnonzero(labels <= 0.5)
            chosen = np.concatenate([positive, rng.choice(negative, size=min(len(negative), negatives), replace=False)])
            if len(chosen):
                xs.append(windows(item["plate"], item["scale"], np.asarray(item["boxes"])[chosen], width))
                ys.append(labels[chosen])
        x, y = torch.from_numpy(np.concatenate(xs)), torch.from_numpy(np.concatenate(ys))
        order = torch.from_numpy(rng.permutation(len(y)))
        model.train()
        for start in range(0, len(y), batch):
            index = order[start:start + batch]
            xb = x[index].to(target)
            if rng.random() < 0.5:  # léger bruit photométrique sur le canal image
                xb[:, 0] = xb[:, 0] * float(rng.uniform(0.8, 1.2)) + float(rng.normal(0, 0.1))
            loss = nn.functional.binary_cross_entropy_with_logits(model(xb), y[index].to(target))
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            scheduler.step()
    return model.eval()


@torch.no_grad()
def score(model: BoxScorerNet, plate: np.ndarray, scale: float, boxes: np.ndarray, width: int,
          batch: int = 2048) -> np.ndarray:
    """Probabilité « vrai caractère » de chaque boîte."""
    if not len(boxes):
        return np.zeros(0, dtype=np.float32)
    target = next(model.parameters()).device
    x = torch.from_numpy(windows(plate, scale, boxes, width))
    return np.concatenate([torch.sigmoid(model(x[i:i + batch].to(target))).cpu().numpy() for i in range(0, len(x), batch)])


def combine(probabilities: np.ndarray, box_score: np.ndarray, reject_index: int, power: float) -> np.ndarray:
    """Probabilités SVM pondérées par la note de boîte s : caractères × s^power, `reject` complète à 1."""
    probabilities = np.asarray(probabilities, dtype=np.float64)
    weight = np.power(np.clip(np.asarray(box_score, dtype=np.float64), 1e-6, 1.0), power)[:, None]
    out = probabilities * weight
    out[:, reject_index] = 0.0
    out[:, reject_index] = 1.0 - out.sum(axis=1)
    return out
