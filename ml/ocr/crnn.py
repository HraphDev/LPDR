"""CRNN (CNN + BiLSTM + CTC) entraîné sur nos plaques, second lecteur à côté du SVM HOG.

Décision d'équipe du 2026-12-21. Le réseau lit la plaque préparée entière et produit une suite de codes de
classes (`configs/character_classes.yaml`), sans boîtes de caractères ni SVM. Il sert à vérifier, par accord,
la lecture du lecteur principal ; il ne devient pas lecteur principal sans nouvelle décision.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import cv2
import numpy as np
import torch
from torch import nn


def prepare(gray: np.ndarray, height: int, width: int) -> np.ndarray:
    """Plaque en niveaux de gris → (1, height, width) float32 centrée-réduite, rapport conservé puis complété."""
    if gray.ndim == 3:
        gray = cv2.cvtColor(gray, cv2.COLOR_BGR2GRAY)
    scaled = max(1, min(width, round(gray.shape[1] * height / gray.shape[0])))
    image = cv2.resize(gray, (scaled, height), interpolation=cv2.INTER_AREA).astype(np.float32)
    out = np.full((height, width), float(image.mean()), dtype=np.float32)
    out[:, :scaled] = image
    return ((out - out.mean()) / (out.std() + 1e-3))[None]


def augment(gray: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Variations géométriques et photométriques légères ; l'ordre et l'identité des caractères ne changent pas."""
    h, w = gray.shape[:2]
    left, right = (int(rng.uniform(0, 0.04) * w) for _ in range(2))
    top, bottom = (int(rng.uniform(0, 0.06) * h) for _ in range(2))
    gray = gray[top:h - bottom or h, left:w - right or w]
    h, w = gray.shape[:2]
    angle, scale, shear = rng.uniform(-3, 3), rng.uniform(0.92, 1.04), rng.uniform(-0.12, 0.12)
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
    matrix[0, 1] += shear
    matrix[:, 2] += rng.uniform(-0.03, 0.03, size=2) * (w, h)
    gray = cv2.warpAffine(gray, matrix, (w, h), borderMode=cv2.BORDER_REPLICATE)
    if rng.random() < 0.3:
        factor = rng.uniform(0.35, 0.8)
        small = cv2.resize(gray, (max(4, int(w * factor)), max(4, int(h * factor))), interpolation=cv2.INTER_AREA)
        gray = cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)
    if rng.random() < 0.3:
        gray = cv2.GaussianBlur(gray, (3, 3), rng.uniform(0.3, 1.2))
    gray = gray.astype(np.float32) * rng.uniform(0.7, 1.3) + rng.uniform(-30, 30)
    if rng.random() < 0.3:
        gray = gray + rng.normal(0, rng.uniform(2, 10), gray.shape)
    return np.clip(gray, 0, 255).astype(np.uint8)


class CRNN(nn.Module):
    """CNN (hauteur → 1) puis BiLSTM sur la largeur ; une distribution sur `classes + blanc` par colonne."""

    def __init__(self, classes: int, channels: Sequence[int] = (64, 128, 256, 256), hidden: int = 128,
                 width_downsample: int = 4) -> None:
        """`width_downsample` 4 : une colonne de sortie pour 4 pixels ; 2 : deux fois plus de colonnes, ce qui
        laisse à la CTC la place d'émettre deux chiffres identiques consécutifs."""
        super().__init__()
        if width_downsample not in {2, 4}:
            raise ValueError("width_downsample doit valoir 2 ou 4")
        c1, c2, c3, c4 = channels

        def block(a: int, b: int) -> list[nn.Module]:
            return [nn.Conv2d(a, b, 3, padding=1), nn.BatchNorm2d(b), nn.ReLU(inplace=True)]

        self.cnn = nn.Sequential(
            *block(1, c1), nn.MaxPool2d(2),                     # 16 × W/2
            *block(c1, c2), nn.MaxPool2d(2 if width_downsample == 4 else (2, 1)),  # 8 × W/4 ou W/2
            *block(c2, c3), *block(c3, c3), nn.MaxPool2d((2, 1)),  # 4 × W/4
            *block(c3, c4), *block(c4, c4), nn.MaxPool2d((2, 1)),  # 2 × W/4
            nn.Conv2d(c4, c4, (2, 1)), nn.BatchNorm2d(c4), nn.ReLU(inplace=True), nn.Dropout(0.2))  # 1 × W/4
        self.rnn = nn.LSTM(c4, hidden, num_layers=2, bidirectional=True, batch_first=True, dropout=0.2)
        self.head = nn.Linear(2 * hidden, classes + 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """(B, 1, H, W) → log-probabilités (T, B, classes + 1), blanc à l'indice 0."""
        features = self.cnn(x).squeeze(2).permute(0, 2, 1)
        output, _ = self.rnn(features)
        return self.head(output).log_softmax(2).permute(1, 0, 2)


def build(classes: int, settings: Mapping[str, Any]) -> CRNN:
    """Réseau décrit par les réglages (`channels`, `hidden`, `width_downsample`)."""
    return CRNN(classes, settings.get("channels", (64, 128, 256, 256)), int(settings.get("hidden", 128)),
                int(settings.get("width_downsample", 4)))


def device() -> torch.device:
    return torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def encode(codes: Sequence[str], vocabulary: Sequence[str]) -> list[int]:
    index = {code: i + 1 for i, code in enumerate(vocabulary)}
    return [index[code] for code in codes]


def train(items: Sequence[Mapping[str, Any]], vocabulary: Sequence[str], settings: Mapping[str, Any], seed: int,
          target: torch.device | None = None) -> CRNN:
    """Entraîne sur `{'gray', 'codes'}` avec la perte CTC (calculée sur CPU), augmentation à chaque époque."""
    target = target or device()
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    height, width = int(settings["height"]), int(settings["width"])
    epochs, batch = int(settings["epochs"]), int(settings["batch_size"])
    model = build(len(vocabulary), settings).to(target)
    optimizer = torch.optim.AdamW(model.parameters(), lr=float(settings["learning_rate"]), weight_decay=1e-4)
    steps = epochs * -(-len(items) // batch)
    scheduler = torch.optim.lr_scheduler.OneCycleLR(optimizer, float(settings["learning_rate"]), total_steps=steps)
    labels = [encode(item["codes"], vocabulary) for item in items]
    for _ in range(epochs):
        model.train()
        order = rng.permutation(len(items))
        for start in range(0, len(order), batch):
            chosen = order[start:start + batch]
            x = torch.from_numpy(np.stack([prepare(augment(items[i]["gray"], rng), height, width) for i in chosen])).to(target)
            log_probs = model(x).float().cpu()
            targets = torch.tensor([code for i in chosen for code in labels[i]], dtype=torch.long)
            lengths = torch.tensor([len(labels[i]) for i in chosen], dtype=torch.long)
            frames = torch.full((len(chosen),), log_probs.shape[0], dtype=torch.long)
            loss = nn.functional.ctc_loss(log_probs, targets, frames, lengths, blank=0, zero_infinity=True)
            optimizer.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            optimizer.step()
            scheduler.step()
    return model.eval()


def greedy_decode(log_probs: np.ndarray, vocabulary: Sequence[str]) -> tuple[list[str], list[float]]:
    """Décodage CTC glouton d'une plaque (T, classes + 1) : codes et probabilité maximale de chaque caractère émis."""
    probs = np.exp(log_probs)
    best = probs.argmax(axis=1)
    codes, confidences, previous = [], [], 0
    for t, index in enumerate(best):
        if index != 0 and index != previous:
            codes.append(vocabulary[index - 1])
            confidences.append(float(probs[t, index]))
        elif index != 0 and index == previous and confidences:
            confidences[-1] = max(confidences[-1], float(probs[t, index]))
        previous = index
    return codes, confidences


@torch.no_grad()
def read(model: CRNN, grays: Sequence[np.ndarray], vocabulary: Sequence[str], settings: Mapping[str, Any],
         batch: int = 128) -> list[tuple[list[str], float]]:
    """Lecture de plaques : (codes, confiance = probabilité minimale des caractères émis)."""
    target = next(model.parameters()).device
    out = []
    for start in range(0, len(grays), batch):
        x = torch.from_numpy(np.stack([prepare(g, int(settings["height"]), int(settings["width"])) for g in grays[start:start + batch]]))
        log_probs = model(x.to(target)).float().cpu().numpy()
        for b in range(log_probs.shape[1]):
            codes, confidences = greedy_decode(log_probs[:, b], vocabulary)
            out.append((codes, min(confidences) if confidences else 0.0))
    return out


def read_ensemble(models: Sequence[CRNN], grays: Sequence[np.ndarray], vocabulary: Sequence[str],
                  settings: Mapping[str, Any], min_votes: int | None = None) -> list[tuple[list[str], float]]:
    """Lecture par vote majoritaire : chaque modèle décode seul ; la lecture retenue est celle donnée à
    l'identique par au moins `min_votes` modèles (par défaut la majorité stricte), sinon aucune lecture.

    Moyenner les probabilités des modèles ne convient pas à la CTC : chaque modèle place ses caractères sur des
    colonnes un peu différentes et la moyenne dilue les caractères dans le blanc (notebook 187, mesuré sur train).
    """
    from collections import Counter

    needed = min_votes or len(models) // 2 + 1
    reads = [read(model, grays, vocabulary, settings) for model in models]
    out = []
    for i in range(len(grays)):
        votes = Counter(tuple(r[i][0]) for r in reads)
        codes, count = votes.most_common(1)[0]
        if count >= needed and codes:
            out.append((list(codes), min(r[i][1] for r in reads if tuple(r[i][0]) == codes)))
        else:
            out.append(([], 0.0))
    return out
