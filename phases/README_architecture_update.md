# Mise à jour du README : architecture et périmètre de YOLO

> Remplacer les sections indiquées du README par le contenu ci-dessous.

## §2 Principes directeurs — ajouter une ligne au tableau

| Principe | Description |
|---|---|
| **YOLO limité à la détection** | Contrainte imposée par l'encadrant : YOLO11 n'est utilisé que pour localiser la plaque. Il n'est jamais utilisé pour segmenter ou classer les caractères. Tout le reste du projet fonctionne sans YOLO. |

## §3 Architecture globale — remplacer le diagramme du pipeline

```mermaid
flowchart LR
    IN["Image ou frame vidéo"] --> DET["Detector : YOLO11<br/>localisation uniquement"]
    DET --> EXT["Plate Extractor<br/>OpenCV : crop et rectification"]
    EXT --> SEG["Char Segmenter<br/>OpenCV : seuillage, contours"]
    SEG --> HOG["Features HOG<br/>sans YOLO"]
    HOG --> SVM["Recognizer : SVM<br/>classification des caractères"]
    SVM --> VAL["Validator<br/>format marocain + confiance"]
    VAL --> OUT["Résultat : completed, low_confidence,<br/>not_recognized, no_plate_detected"]
```

## §3 Model A — ajouter en tête de section

> **Périmètre :** ce modèle est le seul composant qui utilise YOLO. Son rôle est de produire une bounding box autour de la plaque.

## §3 Model B — ajouter en tête de section

> **Périmètre :** ce modèle **n'utilise pas YOLO**. Il reçoit en entrée une plaque rectifiée produite par la détection, puis segmente, extrait des features HOG et classe chaque caractère avec un SVM.

## §3 Model B — PaddleOCR

Retiré du pipeline. Ce serait un second modèle deep learning de reconnaissance, hors du périmètre autorisé.

## §4 Structure du dépôt — ajouter sous l'arborescence

> **Règle d'import :** seuls `ml/detection/` et `src/pipeline/detector.py` peuvent importer `ultralytics`. `src/pipeline/char_segmenter.py`, `src/pipeline/svm_recognizer.py` et `ml/recognition/` ne doivent jamais en dépendre.

## §6 Stack technique — remplacer le tableau

| Couche | Technologie | Périmètre exact |
|---|---|---|
| Détection de plaque | YOLO11 (PyTorch) | **Localisation uniquement** |
| Traitement d'image | OpenCV | Crop, rectification, segmentation des caractères |
| Features | HOG (scikit-image ou OpenCV) | Vecteur par caractère |
| Reconnaissance des caractères | SVM (scikit-learn, `SVC(probability=True)`) | **Classification des caractères uniquement** |
| Validation | Python | Format de plaque marocaine, seuil de confiance |
| Suivi d'expériences | MLflow | Toutes les expériences |
| Annotation | CVAT | Boîtes (plaques) et étiquettes (caractères) |

## §10 Tests — ajouter un test d'architecture

```python
# tests/test_architecture.py
import ast
from pathlib import Path

ALLOWED = {
    Path("src/pipeline/detector.py"),
    *Path("ml/detection").rglob("*.py"),
}

def test_ultralytics_only_in_detection():
    for py in Path(".").rglob("*.py"):
        if ".venv" in py.parts or py in ALLOWED:
            continue
        tree = ast.parse(py.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            assert not any(n.startswith("ultralytics") for n in names), (
                f"{py} importe ultralytics hors du module de détection"
            )
```

## §14 Conventions — ajouter dans **Règles**

- Toute Pull Request qui importe YOLO hors de la détection est refusée en revue.

## §5 Phases — ajouter une note

> Le projet est organisé en **5 phases**, détaillées dans le dossier `phases/`. Les phases 1 à 3 sont la chaîne ML, la phase 4 l'intégration et l'API, la phase 5 l'interface et le déploiement.

## §16 Suivi d'avancement — remplacer la liste

- [ ] **Phase 1** — Données marocaines : sourcing, exploration, annotation, splits
- [ ] **Phase 2** — Détection de plaque (YOLO11, localisation uniquement)
- [ ] **Phase 3** — Reconnaissance (segmentation OpenCV + HOG + SVM)
- [ ] **Phase 4** — Pipeline intégré, backend FastAPI, PostgreSQL, MinIO, Celery
- [ ] **Phase 5** — Frontend React, tests, Docker Compose
