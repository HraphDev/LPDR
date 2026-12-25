# Phase 2 — Détection de plaque (YOLO11)

**Semaines :** 3–4

> **Contrainte :** c'est le **seul** module du projet qui utilise YOLO. Il ne fait que localiser la plaque.

**Entrée :** image complète du véhicule.
**Sortie :** bounding box `[x1, y1, x2, y2]`, `class: license_plate`, `confidence`.

**Livrable :** poids YOLO11 entraînés dans `models/detection/`, rapport d'évaluation, `detector.py`.

> Cette phase s'arrête à la **boîte** de la plaque. Le recadrage et la rectification sont réalisés au début de la phase 3.

## 2.1 Tâches

1. Configurer `ml/detection/dataset.yaml` à partir du dataset de la phase 1.
2. Définir la taille d'entrée et le prétraitement. Ils doivent être identiques à l'entraînement et à l'inférence, en tenant compte du redimensionnement « stretch » de la source 1 (voir phase 1).
3. Transfer learning sur YOLO11n via PyTorch MPS sur le Mac Apple Silicon M1 du projet. La mémoire unifiée disponible n'étant pas précisée, commencer avec `imgsz=640`, `batch=4`; si MPS manque de mémoire, réduire d'abord le batch à 2 puis la taille à 512 et consigner les valeurs effectivement utilisées.
4. Entraîner et suivre les runs dans MLflow.
5. Évaluer : mAP@50, mAP@50-95, precision, recall.
6. Tester les scénarios : plaque nette, plusieurs véhicules, aucun véhicule, nuit, flou, inclinaison.
7. Écrire `src/pipeline/detector.py` : chargement des poids, méthode `detect(image)`.

## 2.2 Règles

- Aucun import `ultralytics` en dehors de `ml/detection/` et `src/pipeline/detector.py`.
- Les images de test ne servent jamais à l'entraînement ni à la validation.
- Confirmer avec l'encadrant que la détection de plaque est bien le périmètre autorisé pour YOLO.

## 2.3 Métriques

| Métrique | Objectif (fixé en fin de phase 1) | Résultat |
|---|---|---|
| mAP@50 | à définir | 0,97734 (test, 294 images) |
| mAP@50-95 | à définir | 0,74327 (test, 294 images) |
| Precision | à définir | 0,97936 (test, 294 images) |
| Recall | à définir | 0,96820 (test, 294 images) |

## 2.4 Critères de sortie

- [ ] Métriques documentées sur le split test
- [ ] `detector.py` testé unitairement
- [ ] Test d'architecture vert (README §10)
- [ ] Périmètre YOLO validé par l'encadrant

## Exécution locale

Les manifestes et annotations sont préparés par `notebooks/01_dataset_exploration.ipynb`. YOLO11n a été entraîné sur MPS et le meilleur poids a été figé. Les métriques de validation et l'unique évaluation test sont consignées dans [`phase_status.md`](phase_status.md) et `models/detection/evaluation.json`.

```bash
uv sync --all-groups
uv run python -m ipykernel install --prefix .venv --name m-alpr-uv --display-name 'M-ALPR (uv)'
uv run jupyter lab
uv run python -m ml.detection.train
uv run python -m ml.detection.evaluate --weights models/detection/runs/<run>/weights/best.pt
uv run python -m ml.detection.predict <image-ou-dossier> --weights models/detection/runs/<run>/weights/best.pt
```

Le notebook `notebooks/03_detection_experiments.ipynb` est le point d'entrée guidé de la phase. Il pilote les routines de détection autorisées sous `ml/detection/`; les commandes CLI ci-dessus sont disponibles pour les exécutions automatisées. Le meilleur poids est `models/detection/best.pt`. Le premier run prévoyait 100 époques et a été arrêté après 20 époques complètes à cause de la durée MPS; `configs/detection.yaml` fixe maintenant 20 époques pour les prochaines exécutions.

L'entraînement utilise uniquement `train` et `val`; le split `test` n'est appelé que par le script d'évaluation, une fois les hyperparamètres fixés. Les sorties d'entraînement et poids restent sous `models/detection/`, exclus de Git. MLflow est enregistré dans `mlruns/` par défaut.

Le prétraitement documenté est le letterbox vers `imgsz=640`, conservant le ratio d'aspect et complétant les marges. Ultralytics applique ce redimensionnement à l'entraînement et à la prédiction avec la même taille d'entrée. Les 420 images installées de la source ayoubalaoui0 sont 640×640; leur ratio avant redimensionnement est **À VÉRIFIER**, donc une déformation est possible. La source Roboflow annoncée en stretch 640×640 n'a pas été téléchargée.

Ultralytics est distribué sous licence AGPL-3.0 (ou licence entreprise distincte selon l'usage). Vérifier les conditions applicables avant toute redistribution ou utilisation commerciale. Les résultats de validation sont exploratoires; les métriques test restent à mesurer une fois le meilleur poids figé.
