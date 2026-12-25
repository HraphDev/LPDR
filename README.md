# M-ALPR — Reconnaissance de plaques d'immatriculation marocaines

Système complet de reconnaissance automatique des plaques marocaines : détection YOLO11, reconnaissance SVM + CRNN, backend FastAPI et interface web React.

## Résultats

| Métrique | Score |
|---|---|
| Détection (mAP@50) | 97,7 % |
| Plaques lues | 81 % (39/48) |
| Précision des lectures | 95 % (37/39) |

Pipeline : YOLO11 → crop/rectification → SVM (HOG) + CRNN (vote) → validation.

## Structure du projet

```
M-ALPR/
├── src/pipeline/          # Moteur d'inférence (detector, SVM, CRNN, validator)
├── backend/               # API FastAPI, auth, services, Celery worker
│   ├── app/api/routes/    # Endpoints REST
│   ├── app/services/      # Logique métier
│   ├── app/models/        # Modèles SQLAlchemy
│   └── alembic/           # Migrations
├── frontend/              # React 19 + Vite + Tailwind
├── ml/                    # Scripts d'entraînement (détection, OCR, prétraitement)
├── configs/               # Fichiers YAML de configuration
├── notebooks/             # Expérimentations Jupyter
├── tests/                 # Tests unitaires et d'intégration
├── infrastructure/        # Docker, CVAT
├── data/                  # Données (non versionnées)
├── models/                # Poids entraînés (non versionnés)
├── docker-compose.yml
└── pyproject.toml
```

## Prérequis

- Python ≥ 3.11
- [uv](https://docs.astral.sh/uv/) (gestionnaire de paquets)
- Docker et Docker Compose
- Node.js ≥ 18 (pour le frontend)

## Installation

```bash
# 1. Cloner le dépôt
git clone https://github.com/<organisation>/M-ALPR.git
cd M-ALPR

# 2. Installer les dépendances Python
uv sync --all-groups

# 3. Configurer l'environnement
cp .env.example .env
# Modifier .env : renseigner POSTGRES_PASSWORD, MINIO_SECRET_KEY, JWT_SECRET_KEY
```

## Lancer le projet

### Services Docker (PostgreSQL, Redis, MinIO)

```bash
docker compose up -d
```

### Backend (API FastAPI)

```bash
# Appliquer les migrations
uv run alembic upgrade head

# Créer un utilisateur admin
uv run python -m backend.app.cli create-user --username admin --email admin@example.com --role admin

# Lancer l'API
uv run uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### Worker vidéo (Celery)

```bash
PYTHONPATH=. uv run celery -A backend.app.celery_app:celery_app worker --pool=solo --loglevel=info
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

L'application est accessible sur [http://localhost:5173](http://localhost:5173).

## API REST

| Méthode | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/auth/token` | Authentification |
| `POST` | `/api/v1/detection/image` | Analyser une image |
| `POST` | `/api/v1/detection/video` | Soumettre une vidéo |
| `GET` | `/api/v1/detection/{id}` | Résultat d'une détection |
| `GET` | `/api/v1/history` | Historique |
| `GET` | `/api/v1/health` | État du système |

## Tests

```bash
uv run pytest
```

178 tests couvrent le pipeline, le backend, l'architecture et les modèles.

## Stack technique

| Composant | Technologie |
|---|---|
| Détection | YOLO11 (PyTorch) |
| Reconnaissance | HOG + SVM, CRNN (vote), Nuqta OCR |
| Backend | FastAPI, PostgreSQL, MinIO, Celery + Redis |
| Frontend | React 19, Vite, Tailwind CSS |
| Déploiement | Docker Compose |

## Architecture du pipeline

```
Image → YOLO11 (détection) → Crop/Rectification → Segmentation (OpenCV)
  → SVM (HOG) + LatticeDecoder → CRNN (vote de 5 modèles) → Validation
```

Si SVM et CRNN sont d'accord, la lecture est acceptée. Sinon, Nuqta (modèle pré-entraîné) peut départager. Le système retourne `not_recognized` plutôt que d'inventer un numéro.
