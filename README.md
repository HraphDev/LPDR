# 🇲🇦 M-ALPR — Moroccan License Plate Recognition System

> Application complète de reconnaissance automatique des plaques d'immatriculation marocaines : de la donnée brute jusqu'à une application web déployée.

![Status](https://img.shields.io/badge/status-in%20development-orange)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688)
![React](https://img.shields.io/badge/frontend-React-61DAFB)
![YOLO](https://img.shields.io/badge/detection-YOLO11-purple)
![SVM](https://img.shields.io/badge/recognition-HOG%20%2B%20SVM-green)
![License](https://img.shields.io/badge/license-TBD-lightgrey)

---

## 📑 Sommaire

1. [Objectif du projet](#1--objectif-du-projet)
2. [Principes directeurs](#2--principes-directeurs)
3. [Architecture globale](#3--architecture-globale)
4. [Structure du dépôt](#4--structure-du-dépôt)
5. [Les 8 phases du projet](#5--les-8-phases-du-projet)
6. [Stack technique](#6--stack-technique)
7. [API REST](#7--api-rest)
8. [Base de données et stockage](#8--base-de-données-et-stockage)
9. [Frontend](#9--frontend)
10. [Stratégie de tests](#10--stratégie-de-tests)
11. [Déploiement](#11--déploiement)
12. [Roadmap (12 semaines)](#12--roadmap-12-semaines)
13. [Démarrage rapide](#13--démarrage-rapide)
14. [Conventions de travail en équipe](#14--conventions-de-travail-en-équipe)
15. [Sécurité et données personnelles](#15--sécurité-et-données-personnelles)
16. [Suivi d'avancement](#16--suivi-davancement)

---

## 1. 🎯 Objectif du projet

Développer une application capable de :

1. **Recevoir** une image ou une vidéo contenant un ou plusieurs véhicules ;
2. **Détecter** automatiquement la plaque marocaine ;
3. **Extraire** son contenu (reconnaissance des caractères) ;
4. **Enregistrer** le résultat dans une plateforme de supervision (historique, recherche, statistiques).

Nous construisons un **véritable produit logiciel**, utilisable par une entreprise, et non un simple notebook de Computer Vision.

**Chaîne complète :**

```
Dataset → Data Engineering → Deep Learning → Computer Vision Pipeline → Backend → Database → Frontend → Application déployée
```

---

## 2. 🧭 Principes directeurs

| Principe | Description |
|---|---|
| **Données d'abord** | On ne lance **aucun** entraînement avant d'avoir compris et documenté le dataset. |
| **IA indépendante du backend** | Le moteur IA (`src/pipeline`) ne contient **aucune** requête base de données ni logique frontend. FastAPI appelle le pipeline, jamais l'inverse. |
| **Chaque outil à sa place** | YOLO (deep learning) localise la plaque ; OpenCV segmente les caractères ; le SVM (machine learning classique) les classifie. Chaque étape est testée et évaluée séparément. |
| **Monolithe modulaire** | Un seul dépôt, des modules clairement séparés. Pas de microservices au départ. |
| **Ordre du développement** | On ne commence **pas** React avant d'avoir un moteur IA fonctionnel. |
| **Honnêteté du système** | Le système retourne `low_confidence` ou `not_recognized` plutôt que d'inventer un numéro de plaque. |
| **Tester tôt** | Les tests sont écrits au fil du développement, pas à la fin. |

---

## 3. 🏗️ Architecture globale

### Vue d'ensemble

```mermaid
flowchart TD
    A[PHASE 1 — Dataset Engineering<br/>Collection • Exploration • Cleaning • Annotation] --> B[PHASE 2 — Data Preparation<br/>Labeling • Augmentation • Train/Val/Test]
    B --> C[PHASE 3 — AI Model Development<br/>YOLO detection • Segmentation + SVM • Évaluation]
    C --> D[PHASE 4 — Computer Vision Pipeline<br/>Detect → Crop → Rectify → Recognize → Validate]
    D --> E[PHASE 5 — Backend<br/>FastAPI • Auth • Jobs]
    E --> F[PHASE 6 — Frontend<br/>React • Dashboard • Upload • Analytics]
    F --> G[PHASE 7 — Testing & Optimization]
    G --> H[PHASE 8 — Deployment<br/>Docker • Compose • Nginx • Monitoring]
```

### Architecture applicative

```mermaid
flowchart LR
    U[Utilisateur] --> FE[React Frontend]
    FE --> N[Nginx]
    N --> API[FastAPI REST API<br/>Auth • Validation • Routing]
    API --> DS[Detection Service<br/>images]
    API --> JS[Job Service<br/>vidéos]
    DS --> P[ALPR Pipeline<br/>YOLO + OpenCV + SVM]
    JS --> W[Celery Worker] --> P
    JS <--> R[(Redis)]
    API --> DB[(PostgreSQL)]
    API --> S3[(MinIO<br/>images / vidéos / crops)]
```

### Pipeline de vision par ordinateur

```
Image d'entrée  →  Detector (YOLO)  →  Plate Extractor (OpenCV crop)
                →  Rectification    →  Segmentation des caractères (OpenCV)
                →  Features HOG     →  Classifieur SVM (un caractère à la fois)
                →  Validator (format + confiance)  →  Résultat structuré
```

Le pipeline doit gérer explicitement :

- aucune plaque détectée ;
- segmentation incohérente (nombre de caractères inattendu) ;
- reconnaissance incertaine (confiance faible du SVM) ;
- plusieurs plaques dans la même image ;
- plaque floue, de nuit, partiellement masquée.

---

## 4. 📁 Structure du dépôt

```
M-ALPR/
│
├── data/                       # Données (non versionnées dans Git → voir DVC / .gitignore)
│   ├── raw/                    # Données brutes, jamais modifiées
│   ├── processed/              # Données nettoyées
│   ├── annotated/              # Annotations (format YOLO)
│   └── splits/                 # train / val / test
│
├── notebooks/                  # Exploration et expérimentations
│   ├── 01_dataset_exploration.ipynb
│   ├── 02_image_analysis.ipynb
│   ├── 03_detection_experiments.ipynb
│   └── 04_ocr_experiments.ipynb
│
├── ml/                         # Recherche & entraînement (partie scientifique)
│   ├── detection/              # dataset.yaml, train.py, evaluate.py, predict.py
│   ├── recognition/            # segmentation.py, features.py (HOG), dataset.py,
│   │                           # train_svm.py, evaluate.py
│   ├── preprocessing/          # enhancement.py, rectification.py
│   └── experiments/mlflow/     # Suivi d'expériences
│
├── src/                        # Moteur d'inférence (indépendant du backend)
│   ├── core/                   # config.py, logging.py
│   ├── pipeline/               # detector.py (YOLO), plate_extractor.py,
│   │                           # char_segmenter.py, svm_recognizer.py,
│   │                           # validator.py, alpr_pipeline.py
│   └── storage/                # file_manager.py
│
├── backend/                    # API FastAPI
│   ├── app/
│   │   ├── api/                # routes/ (detection, history, analytics, auth), schemas/, dependencies.py
│   │   ├── models/             # Modèles SQLAlchemy
│   │   ├── repositories/       # Accès aux données
│   │   ├── services/           # Logique métier
│   │   ├── database/
│   │   └── main.py
│   └── tests/
│
├── frontend/                   # Application React
│   ├── src/                    # components, pages, layouts, services, hooks, assets
│   └── package.json
│
├── infrastructure/             # docker/, nginx/, monitoring/
├── tests/                      # test_pipeline.py, test_detection.py, test_recognition.py
├── models/                     # Modèles entraînés (detection/ : poids YOLO, recognition/ : SVM .joblib)
├── configs/
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

**Séparation des responsabilités :**

| Dossier | Rôle |
|---|---|
| `ml/` | Expérimentations scientifiques et entraînement |
| `src/` | Moteur d'inférence réutilisable |
| `backend/` | Exposition du moteur via API, auth, persistance |
| `frontend/` | Interface utilisateur |

---

## 5. 🧩 Les 8 phases du projet

### Phase 1 — Dataset Engineering ⚠️ *première phase à réaliser*

> **Ne commencez surtout pas par entraîner YOLO.** Commencez par comprendre les données.

**Étape 1 — Exploration.** À analyser :

- nombre total d'images ;
- formats et résolutions ;
- images dupliquées et floues ;
- conditions lumineuses ;
- taille et position des plaques ;
- plaques partiellement cachées ;
- qualité et lisibilité des caractères.

**Étape 2 — Annotation.** Si le dataset ne contient que des photos de véhicules, il faut annoter la position des plaques. Outil recommandé : **CVAT**.

Format YOLO (valeurs normalisées entre 0 et 1) :

```
class_id center_x center_y width height
```

**Étape 3 — Découpage du dataset :**

| Split | Part |
|---|---|
| Training | 70 % |
| Validation | 15 % |
| Test | 15 % |

> ⚠️ **Fuite de données :** si plusieurs photos représentent le même véhicule, elles doivent toutes être dans **le même ensemble**, sinon l'évaluation est faussée.

**Livrable :** un dataset marocain annoté, documenté et prêt à entraîner.

**Trois premières tâches de l'équipe :**

1. Inspecter le dataset complet et comprendre sa structure.
2. Déterminer si les images ont des **annotations de bounding boxes** et des **transcriptions de plaques** (nécessaires pour fabriquer les étiquettes de caractères du SVM).
3. Construire le notebook d'exploration avec statistiques et visualisations.

---

### Phase 2 — Data Preparation

- Labeling final et contrôle qualité des annotations.
- Augmentation (luminosité, flou, rotation, bruit, perspective…).
- Création des splits `train / val / test` sans fuite de données.
- Construction du **dataset de caractères** (un crop par caractère + son étiquette) pour le SVM.
- Versionnement des données et des splits.

---

### Phase 3 — AI Model Development

#### Model A — Détection de plaque

| Élément | Choix |
|---|---|
| Architecture | YOLO11 |
| Framework | PyTorch |
| Entrée | Image complète du véhicule |
| Sortie | Bounding box |
| Entraînement | Transfer learning |
| Métriques | mAP, Precision, Recall |

Sortie attendue :

```json
{ "class": "license_plate", "confidence": 0.96, "bbox": [120, 240, 380, 330] }
```

#### Model B — Reconnaissance des caractères (segmentation + HOG + SVM)

La lecture de la plaque se fait en trois étapes, sans OCR deep learning :

| Étape | Outil | Rôle |
|---|---|---|
| 1. Segmentation | OpenCV (seuillage adaptatif, contours, filtrage par taille et position) | Isoler chaque caractère de la plaque rectifiée |
| 2. Features | HOG (OpenCV ou scikit-image), caractère redimensionné (ex. 32×32) | Transformer chaque caractère en vecteur numérique |
| 3. Classification | SVM (scikit-learn), noyau RBF, `C` et `gamma` choisis par validation croisée | Prédire la classe du caractère (chiffres + lettres présentes sur les plaques marocaines) |

Le texte de la plaque est reconstitué en ordonnant les caractères selon leur position ; le `Validator` vérifie ensuite que le résultat respecte le format d'une plaque marocaine. La confiance de la plaque est dérivée des probabilités du SVM (`SVC(probability=True)`) : on retient la **plus faible** confiance parmi les caractères.

> **Données nécessaires :** des crops de caractères individuels avec leur étiquette. Si le dataset ne fournit que la transcription de la plaque, on segmente automatiquement, on aligne les caractères avec la transcription quand le nombre de segments est exact, et on vérifie à la main les autres cas.

> **Limite assumée :** HOG + SVM dépend fortement de la qualité de la segmentation (caractères collés, plaque floue, de nuit, sale). Si le nombre de caractères est incohérent, le système retourne `not_recognized` plutôt que de deviner. PaddleOCR peut être gardé comme **baseline de comparaison** (optionnel).

Sortie attendue :

```json
{ "plate_text": "EXAMPLE_PLATE", "confidence": 0.94 }
```

*(Le texte ci-dessus est un exemple de format de sortie, pas un format réel de plaque.)*

#### Évaluation

Chaque modèle est évalué **indépendamment**, puis **ensemble**.

| Cible | Métriques |
|---|---|
| YOLO | mAP@50, mAP@50-95 |
| Segmentation | Taux de plaques correctement segmentées (nombre de caractères exact) |
| SVM | Character Accuracy, Exact Match Accuracy, matrice de confusion |
| Pipeline complet | End-to-end accuracy |
| Système | Latence, FPS |

---

### Phase 4 — Computer Vision Pipeline

C'est le moteur central qui connecte les modèles. Squelette de la classe principale :

```python
class ALPRPipeline:
    def __init__(self, detector, recognizer):
        self.detector = detector
        self.recognizer = recognizer

    def process_image(self, image):
        plates = self.detector.detect(image)
        results = []
        for plate in plates:
            crop = extract_plate(image, plate.bbox)
            text = self.recognizer.recognize(crop)
            results.append({
                "bbox": plate.bbox,
                "plate_text": text.text,
                "confidence": text.confidence,
            })
        return results


class SVMRecognizer:
    def __init__(self, segmenter, extractor, svm):
        self.segmenter = segmenter   # OpenCV : plaque -> liste d'images de caractères
        self.extractor = extractor   # HOG : image de caractère -> vecteur
        self.svm = svm               # scikit-learn SVC(probability=True)

    def recognize(self, plate_crop):
        chars = self.segmenter.segment(plate_crop)
        if not chars:
            return Result(text="", confidence=0.0)
        X = [self.extractor(c) for c in chars]
        probas = self.svm.predict_proba(X)
        labels = self.svm.classes_[probas.argmax(axis=1)]
        return Result(
            text="".join(labels),
            confidence=float(probas.max(axis=1).min()),
        )
```

> Ceci est un **squelette d'architecture** : l'extraction, la rectification, la validation et la gestion d'erreurs sont à implémenter séparément.

---

### Phase 5 — Backend (FastAPI)

- API REST, authentification, logique métier.
- Service de détection (images) et service de jobs (vidéos).
- Traitement vidéo **asynchrone** avec **Celery + Redis** pour ne pas bloquer l'utilisateur.

### Phase 6 — Frontend (React)

Dashboard, upload image/vidéo, historique, recherche, analytics. Voir [section 9](#9--frontend).

### Phase 7 — Testing & Optimization

Tests unitaires, modèles, intégration, API/UI, performance, sécurité. Voir [section 10](#10--stratégie-de-tests).

### Phase 8 — Deployment

Docker, Docker Compose, Nginx, monitoring. Voir [section 11](#11--déploiement).

---

## 6. 🛠️ Stack technique

| Couche | Technologie |
|---|---|
| Langage principal | Python |
| Deep Learning (détection) | PyTorch |
| Détection de plaque | YOLO11 |
| Traitement d'image | OpenCV |
| Segmentation & features | OpenCV, scikit-image (HOG) |
| Reconnaissance des caractères | SVM (scikit-learn), PaddleOCR en baseline de comparaison (optionnel) |
| Suivi d'expériences | MLflow |
| Annotation | CVAT |
| Backend | FastAPI |
| File de tâches | Celery + Redis |
| Base de données | PostgreSQL |
| Stockage objets | MinIO |
| Frontend | React.js + Material UI ou Tailwind CSS |
| Déploiement | Docker, Docker Compose, Nginx |

**Matériel de référence :** GPU laptop RTX 5050 (8 Go VRAM) — suffisant pour entraîner les petits modèles YOLO. Le SVM s'entraîne sur CPU, en quelques minutes. Commencer avec des résolutions et batch sizes modérés, puis optimiser selon la VRAM disponible.

> **Licence :** Ultralytics YOLO est distribué sous licence AGPL-3.0 (une licence entreprise payante existe). À vérifier avant toute utilisation commerciale.

---

## 7. 🔌 API REST

| Méthode | Endpoint | Fonction |
|---|---|---|
| `POST` | `/api/v1/detection/image` | Analyser une image |
| `POST` | `/api/v1/detection/video` | Soumettre une vidéo |
| `GET` | `/api/v1/detection/{id}` | Récupérer un résultat |
| `GET` | `/api/v1/history` | Historique des détections |
| `GET` | `/api/v1/history/search` | Rechercher une plaque |
| `GET` | `/api/v1/analytics/overview` | Statistiques globales |
| `GET` | `/api/v1/health` | État du système |

**Exemple de réponse (image) :**

```json
{
  "status": "completed",
  "detection_id": 1024,
  "detected": true,
  "plate": {
    "text": "EXAMPLE_PLATE",
    "confidence": 0.94,
    "bounding_box": [120, 240, 380, 330]
  },
  "processing_time_ms": 145
}
```

**Statuts de résultat prévus :** `completed`, `low_confidence`, `not_recognized`, `no_plate_detected`.

---

## 8. 🗄️ Base de données et stockage

### Modèle relationnel initial

```mermaid
erDiagram
    USERS ||--o{ MEDIA_FILES : uploads
    MEDIA_FILES ||--o{ DETECTIONS : contains
    MEDIA_FILES ||--o{ PROCESSING_JOBS : triggers

    USERS {
        int id PK
        string username
        string email
        string password_hash
        string role
    }
    MEDIA_FILES {
        int id PK
        string filename
        string file_path
        string media_type
        datetime upload_date
    }
    DETECTIONS {
        int id PK
        int media_id FK
        string plate_text
        float confidence
        json bbox
        datetime timestamp
        string status
    }
    PROCESSING_JOBS {
        int id PK
        int media_id FK
        string job_status
        datetime started_at
        datetime completed_at
    }
    MODEL_VERSIONS {
        int id PK
        string model_name
        string version
        json metrics
        datetime created_at
    }
```

### Répartition du stockage

| Système | Contenu |
|---|---|
| **PostgreSQL** | Utilisateurs, résultats, métadonnées |
| **MinIO** | Images originales, vidéos, plaques extraites |
| **Redis** | Tâches en attente, état des traitements |

---

## 9. 🖥️ Frontend

Application React avec **cinq pages** :

| # | Page | Contenu |
|---|---|---|
| 01 | **Dashboard** | Total des détections, reconnaissances réussies, taux de reconnaissance, activité quotidienne, détections récentes |
| 02 | **Image Detection** | Upload, image originale, bounding box, plaque extraite, texte reconnu |
| 03 | **Video Processing** | Upload vidéo, progression, véhicules détectés, plaques extraites, résumé |
| 04 | **Recognition History** | Recherche par plaque, filtre par date, détails, image originale et crop |
| 05 | **Analytics & Models** | Statistiques de détection, précision OCR, performance des modèles, latence |

---

## 10. 🧪 Stratégie de tests

| Niveau | Ce qu'on vérifie |
|---|---|
| **Unitaires** | Fonctions Python individuelles |
| **Modèles** | Performance de YOLO, de la segmentation et du SVM |
| **Intégration** | Pipeline de détection complet |
| **API / UI** | Fonctionnement de l'application |

**Scénarios obligatoires :**

- [ ] Image avec une plaque clairement visible
- [ ] Image avec plusieurs véhicules
- [ ] Image sans véhicule
- [ ] Plaque floue
- [ ] Image de nuit
- [ ] Plaque partiellement masquée
- [ ] Plaque inclinée ou en perspective (rectification)
- [ ] Segmentation incohérente (nombre de caractères inattendu) → retourne `not_recognized`
- [ ] SVM peu sûr de ses prédictions → retourne `low_confidence`

---

## 11. 🐳 Déploiement

L'application finale tourne entièrement via **Docker Compose** :

| Service | Rôle |
|---|---|
| `nginx` | Reverse proxy |
| `frontend` | Conteneur React |
| `backend` | Conteneur FastAPI |
| `postgres` | Base de données |
| `redis` | File de tâches |
| `celery-worker` | Traitement des vidéos |
| `minio` | Stockage objets |

Pour la première version, un environnement Docker **local** suffit. Un déploiement sur VPS cloud pourra suivre.

---

## 12. 🗓️ Roadmap (12 semaines)

| Période | Travail | Livrable |
|---|---|---|
| Semaine 1 | Exploration du dataset | Rapport sur le dataset |
| Semaine 2 | Annotation et préparation | Dataset YOLO |
| Semaines 3–4 | Entraînement YOLO | Modèle de détection |
| Semaine 5 | Segmentation des caractères + dataset de caractères | Segmenteur OpenCV |
| Semaine 6 | Features HOG + entraînement du SVM | Modèle de reconnaissance |
| Semaine 7 | Intégration | Pipeline ALPR complet |
| Semaine 8 | Développement FastAPI | API REST fonctionnelle |
| Semaine 9 | PostgreSQL et stockage | Données persistantes |
| Semaine 10 | Développement React | Application web |
| Semaine 11 | Traitement vidéo et tests | Système complet |
| Semaine 12 | Docker et documentation | Application déployée |

> **L'ordre compte** : pas de frontend avant un moteur IA fonctionnel.

---

## 13. 🚀 Démarrage rapide

> ⚠️ Cette section sera complétée au fur et à mesure de l'avancement du projet.

```bash
# 1. Cloner le dépôt
git clone https://github.com/<organisation>/M-ALPR.git
cd M-ALPR

# 2. Créer l'environnement Python
python -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt

# 3. Configurer l'environnement
cp .env.example .env

# 4. (Plus tard) Lancer toute la stack
docker compose up --build
```

**Première action à réaliser dès maintenant :** ouvrir `notebooks/01_dataset_exploration.ipynb` et produire le rapport d'exploration du dataset.

---

## 14. 🤝 Conventions de travail en équipe

**Branches Git**

| Branche | Usage |
|---|---|
| `main` | Version stable |
| `develop` | Intégration continue |
| `feature/<nom>` | Nouvelle fonctionnalité |
| `fix/<nom>` | Correction de bug |
| `exp/<nom>` | Expérience ML |

**Commits** — format conseillé : `type(scope): message`
Exemples : `feat(pipeline): add plate extractor`, `fix(api): handle empty image`, `docs(readme): update roadmap`.

**Règles**

- Toute modification passe par une **Pull Request** relue par au moins un membre.
- Les **données volumineuses et les poids de modèles** ne sont pas commités dans Git (utiliser `.gitignore`, Git LFS ou DVC).
- Aucun secret (mots de passe, clés) dans le dépôt : tout passe par `.env`.
- Les expériences ML sont tracées dans **MLflow**.
- Le code de `src/pipeline` ne dépend jamais de `backend/` ni de `frontend/`.

**Répartition des rôles (à compléter)**

| Rôle | Responsable |
|---|---|
| Data & annotation | _à définir_ |
| Modèle de détection | _à définir_ |
| Segmentation & SVM | _à définir_ |
| Backend & base de données | _à définir_ |
| Frontend | _à définir_ |
| DevOps & déploiement | _à définir_ |

---

## 15. 🔒 Sécurité et données personnelles

Les plaques d'immatriculation et les images de véhicules peuvent constituer des **données personnelles**. Le projet doit prévoir :

- un **contrôle d'accès** par rôles (authentification, autorisations) ;
- une **durée de conservation limitée** des images et vidéos ;
- la **protection** des plaques stockées (accès restreint, chiffrement si nécessaire) ;
- une vérification de la conformité avec la réglementation applicable (au Maroc, la loi 09-08 et la CNDP) avant toute utilisation en conditions réelles.

---

## 16. ✅ Suivi d'avancement

- [ ] **Phase 1** — Exploration et rapport du dataset
- [ ] **Phase 2** — Annotation, augmentation, splits
- [ ] **Phase 3** — Modèle de détection (YOLO11)
- [ ] **Phase 3** — Segmentation des caractères (OpenCV)
- [ ] **Phase 3** — Modèle de reconnaissance (HOG + SVM)
- [ ] **Phase 4** — Pipeline ALPR intégré
- [ ] **Phase 5** — Backend FastAPI + PostgreSQL + MinIO
- [ ] **Phase 5** — Traitement vidéo asynchrone (Celery + Redis)
- [ ] **Phase 6** — Frontend React
- [ ] **Phase 7** — Tests et optimisation
- [ ] **Phase 8** — Déploiement Docker Compose

---

<p align="center"><i>M-ALPR — de la donnée à l'application, étape par étape.</i></p>

