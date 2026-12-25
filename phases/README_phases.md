# Phases du projet M-ALPR

| Phase | Fichier | Semaines | Contenu | YOLO |
|---|---|---|---|---|
| 1 | [phase_1_donnees.md](phase_1_donnees.md) | 1–2 | Sourcing, dédoublonnage, exploration, annotation, splits | Non |
| 2 | [phase_2_detection.md](phase_2_detection.md) | 3–4 | Entraînement de la détection de plaque | **Oui, seul endroit** |
| 3 | [phase_3_reconnaissance.md](phase_3_reconnaissance.md) | 5–6 | Crop et rectification, segmentation OpenCV, HOG, SVM | Non |
| 4 | [phase_4_pipeline_backend.md](phase_4_pipeline_backend.md) | 7–9 et 11 | Pipeline intégré, API FastAPI, base de données, vidéo asynchrone | Indirect (uniquement via `detector.py`) |
| 5 | [phase_5_frontend_deploiement.md](phase_5_frontend_deploiement.md) | 10–12 | Interface React, tests, Docker Compose | Non |

Ordre : chaque phase dépend de la précédente. Pas de frontend avant un moteur IA fonctionnel.

## Contrainte YOLO

YOLO11 est limité à la **localisation de la plaque** (`ml/detection/` et `src/pipeline/detector.py`). Aucun autre module n'importe `ultralytics`. Un test automatique le vérifie (`tests/test_architecture.py`).

## Points à valider avec l'encadrant

- [ ] Le périmètre exact de YOLO : localisation de la plaque uniquement.
- [ ] PaddleOCR : retiré du projet (décision proposée).
- [ ] Le suivi de véhicules en vidéo se fait sans YOLO (tracker IoU, voir phase 4).
