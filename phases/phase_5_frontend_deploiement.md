# Phase 5 — Frontend, tests et déploiement

**Semaines :** 10–12

**Objectif :** livrer une application utilisable, testée et déployable en local.

## 5.1 Frontend React (semaine 10)

| Page | Contenu |
|---|---|
| Dashboard | Total des détections, taux de reconnaissance, activité, détections récentes |
| Image Detection | Upload, bounding box, plaque extraite, texte reconnu |
| Video Processing | Upload, progression, plaques extraites, résumé |
| Recognition History | Recherche par plaque, filtre par date, détails |
| Analytics & Models | Statistiques, précision, performance des modèles, latence |

Rappel : le frontend ne démarre qu'une fois le moteur IA fonctionnel.

**État au 2026-12-22.** Le frontend React est dans `frontend/` : Vite, Tailwind, React Router, en français.

Les cinq pages tournent sur le backend réel :
- tableau de bord : compteurs, activité sur 14 jours, dernières plaques ;
- photo : boîtes et plaques extraites ;
- vidéo : suivi du job, puis plaques extraites ;
- historique : recherche par plaque, filtre par date, détail avec l'image d'origine et les crops ;
- statistiques : répartition des statuts, temps médian, mesures figées des modèles.

Côté backend :
- deux routes protégées ont été ajoutées (`/detection/{id}/original` et `/detection/{id}/crops/{plaque}`), avec un test propriétaire/autre compte/fichier absent ;
- `processing_time_ms` a été ajouté à l'historique.

Le déploiement Compose complet (nginx, frontend, backend, celery-worker) reste à faire.

## 5.2 Tests (semaine 11)

- Unitaires, modèles, intégration, API et UI (README §10).
- Test d'architecture : aucun import `ultralytics` hors détection.
- Tests de sécurité : contrôle d'accès, accès aux plaques.

## 5.3 Déploiement (semaine 12)

- Docker Compose : nginx, frontend, backend, postgres, redis, celery-worker, minio.
- Documentation d'installation dans le README §13.

## 5.4 Critères de sortie

Ajout du 2026-12-22 : la ville ou province d'immatriculation s'affiche à côté de chaque plaque lue (tableau de bord, photo, vidéo, historique).

- [ ] Toutes les pages fonctionnent avec le backend réel (connexion, tableau de bord, photo et historique vérifiés en local le 2026-12-22 ; vidéo et statistiques à vérifier dans le navigateur)
- [ ] Stack complète démarre avec `docker compose up --build`
- [ ] Tests verts, documentation à jour
