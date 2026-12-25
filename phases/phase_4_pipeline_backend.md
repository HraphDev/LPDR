# Phase 4 — Pipeline intégré et backend

**Semaines :** 7–9, puis 11 pour la vidéo

**Objectif :** relier détection et reconnaissance dans un moteur unique, puis l'exposer par API.

**Livrable :** `ALPRPipeline` fonctionnel, API REST, persistance, traitement vidéo asynchrone.

## 4.1 Pipeline (semaine 7)

1. `ALPRPipeline(detector, recognizer)` : reçoit les composants par injection, ne dépend pas de YOLO directement.
2. `process_image` renvoie une liste de résultats (bbox, texte, confiance, statut).
3. Gérer les cas : aucune plaque, plusieurs plaques, segmentation incohérente, confiance faible.
4. Évaluation end-to-end sur le split test (end-to-end accuracy, latence, FPS).

## 4.2 Backend (semaines 8 et 9)

- FastAPI : routes `detection/image`, `detection/video`, `detection/{id}`, `history`, `history/search`, `analytics/overview`, `health`.
- PostgreSQL pour utilisateurs, détections, métadonnées.
- MinIO pour images, vidéos et crops.
- Authentification par rôles.
- Conservation limitée des images et vidéos (README §15).

## 4.3 Vidéo asynchrone (semaine 11)

- Celery + Redis pour traiter les vidéos sans bloquer l'API.
- **Suivi d'un véhicule entre frames, sans YOLO :** le mode `track` de YOLO est interdit. Le tracker simple par IoU est implémenté dans `src/pipeline/tracker.py`; il n'importe pas `ultralytics`.
- Agrégation des lectures sur plusieurs frames d'un même véhicule : vote sur la lecture la plus fréquente, pondérée par la confiance.
- Test vidéo autorisé disponible localement : MoVITS v3. Il annote les véhicules, pas les plaques. Les deux clips sous les limites (48,04 s, 1 201 frames chacun) ont été scannés; le détecteur a émis 36 et 47 boîtes sur l'ensemble des frames, mais les candidates contrôlées visuellement encadraient le toit ou la carrosserie. Aucune plaque n'a été confirmée.
- Limites d'upload dans `configs/backend.yaml` : 60 secondes, 1 800 frames et 25 MiB. L'API contrôle les métadonnées avant la mise en file; le worker interrompt également le décodage à la limite de frames/durée.

## 4.4 Critères de sortie

- [ ] Pipeline testé sur les scénarios obligatoires du README §10
- [ ] Endpoints documentés (Swagger)
- [ ] Données persistantes dans PostgreSQL
- [ ] Vidéo traitée en tâche de fond, suivi sans YOLO
- [ ] Test d'architecture toujours vert

## État local vérifié

La migration PostgreSQL `0001_initial` est appliquée sur l'instance Compose locale. PostgreSQL, Redis, MinIO local et les processus Celery worker/beat ont été démarrés; le worker répond au ping. MinIO est construit depuis une révision source épinglée, car le dépôt communautaire amont est archivé. Les ports restent liés à `127.0.0.1` et le stockage objet est dans le volume Docker `lpdr_minio_data` (depuis le 2026-12-22 : le dossier `data/object_store/`, sur le Bureau synchronisé par iCloud, provoquait des erreurs 500 « resource deadlock avoided » sur les objets de plus de 128 Kio ; l'ancien dossier est conservé, non utilisé).

Le notebook `notebooks/07_phase3_phase4_readiness.ipynb` vérifie PostgreSQL, Alembic, MinIO et health/auth. `notebooks/09_movits_video_test.ipynb` scanne les clips admissibles et écrit les boîtes non vérifiées dans `data/processed/movits_video_detection_screening.json`; aucune plaque n'a été confirmée après revue des candidats les plus confiants. Une requête HTTP réelle authentifiée vers `/api/v1/detection/image` a renvoyé 503 parce que `models/recognition/svm.joblib` validé est absent; le compte de test a été supprimé. Un upload vidéo réel a été accepté (202), puis le job Celery a échoué sur l’absence du SVM validé. Aucune lecture vidéo n’est validée. Le candidat SVM reste bloqué par ses résultats de validation; ne pas le charger en production.

**Test vidéo réel du 2026-12-22 (configuration v4 figée).** Deux corrections : le worker doit être lancé avec `PYTHONPATH=.` (sinon `No module named 'ml'`), et MinIO utilise le volume Docker `lpdr_minio_data`. Résultats via `/api/v1/detection/video` (202 puis job `completed`) :
- clip de 3 s fabriqué à partir de la photo de validation `IMG-20200725-WA0085.jpg` : plaque lue `54895ب40`, identique à l'étiquette relue ; deux autres pistes `not_recognized` (dont une fausse boîte) ; 76 s de traitement pour 30 images ;
- 6 premières secondes de MOVITS `Videos 5/1/1.avi` (réduites de moitié) : 8 pistes, toutes `not_recognized`, aucun texte inventé ; 36 s pour 150 images ;
- faux fichier vidéo : 400 « Le fichier vidéo est corrompu ou illisible. »
Ces deux clips ne mesurent pas une précision vidéo ; aucune image du split test n'a été utilisée. Les fichiers des analyses 2 à 9 (tests du matin) ont disparu de l'ancien dossier avant le déplacement ; leurs lignes d'historique restent en base.

Le nettoyage S3 a révélé HTTP 500 (`resource deadlock avoided`) dans MinIO. Le média temporaire a été supprimé après arrêt du service et le compte de test retiré de PostgreSQL; l’incident de stockage reste ouvert (voir `phase_status.md`).
