# TaskFlow — Projet Ingénierie DevOps

[![CI/CD TaskFlow](https://github.com/moramous-prog/taskflow-devops/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/moramous-prog/taskflow-devops/actions/workflows/ci-cd.yml)

**TaskFlow** est une application web de gestion de tâches (FastAPI + PostgreSQL + interface web) utilisée comme support d'une chaîne DevOps complète : gestion de code source avec Git/GitHub, intégration continue avec GitHub Actions, conteneurisation Docker, livraison continue sur GitHub Container Registry (GHCR) et déploiement continu automatisé via un runner self-hosted et Docker Compose.

> Projet individuel — Master IGov, module **Ingénierie DevOps**.
> Rapport complet : [`livrables/Rapport_TaskFlow_DevOps.pdf`](livrables/Rapport_TaskFlow_DevOps.pdf) · [`.docx`](livrables/Rapport_TaskFlow_DevOps.docx)

---

## 1. Aperçu de l'application

![Interface TaskFlow](docs/screenshots/01_application.png)

Fonctionnalités :

- créer, modifier, terminer/réouvrir et supprimer des tâches ;
- priorité (basse, moyenne, haute) et date d'échéance ;
- filtres par statut, recherche plein texte et statistiques de progression ;
- API REST documentée automatiquement (Swagger UI sur `/docs`, ReDoc sur `/redoc`) ;
- endpoint de santé `/health` utilisé par Docker et le smoke test de déploiement.

---

## 2. Architecture

```mermaid
flowchart LR
    Dev["Développeur"] -->|"git push / Pull Request"| GH["GitHub"]
    GH --> GA["GitHub Actions"]

    subgraph CI["Intégration continue"]
        direction LR
        L["1. Lint<br/>ruff"] --> T["2. Tests<br/>pytest + PostgreSQL"]
        T --> B["3. Build Docker<br/>+ scan Trivy"]
    end

    GA --> CI
    B -->|"main uniquement : tags sha + latest"| GHCR[("GHCR<br/>ghcr.io")]
    GHCR -->|"docker pull"| R["Runner self-hosted<br/>Windows"]
    R -->|"docker compose up -d"| APP["Conteneur TaskFlow<br/>FastAPI + Uvicorn"]
    R --> DB[("Conteneur<br/>PostgreSQL 16")]
    APP --> DB
    User["Utilisateur"] -->|"HTTP :8010"| APP
```

### Pipeline CI/CD

```mermaid
flowchart LR
    P["Push / PR"] --> L["1. Lint"]
    L --> T["2. Tests + couverture"]
    T --> I["3. Build + Trivy"]
    I -->|"push sur main"| G["4. Push GHCR"]
    G --> D["5. Déploiement<br/>runner self-hosted"]
    D --> S["Smoke test<br/>GET /health"]
```

| Étape | Outil | Rôle |
|---|---|---|
| Gestion du code | Git + GitHub | Versionnement, historique par étapes, dépôt public |
| Intégration continue | GitHub Actions | Lint, tests automatisés, build, scan de sécurité |
| Qualité | Ruff, pytest, pytest-cov | Style, 37 tests, couverture ≥ 85 % (98,15 % en CI, 99,07 % en local) |
| Base de tests CI | PostgreSQL 16 (service conteneurisé) | Tests d'intégration sur la vraie base |
| Conteneurisation | Docker (build multi-étapes) | Image légère `python:3.12-slim`, utilisateur non-root, healthcheck |
| Orchestration locale | Docker Compose | Stack `app` + `db` (dev et production) |
| Registre d'images | GitHub Container Registry (GHCR) | Images taguées `sha-<commit>` et `latest` |
| Sécurité | Trivy | Scan des vulnérabilités `CRITICAL` / `HIGH` de l'image |
| Déploiement continu | Runner self-hosted + Docker Compose | Déploiement automatique après publication de l'image |
| Application | FastAPI, SQLAlchemy 2, Pydantic, Uvicorn | API REST + interface web statique |

---

## 3. Structure du dépôt

```text
taskflow/
├── .github/workflows/ci-cd.yml     # Pipeline CI/CD complet (5 jobs)
├── app/
│   ├── main.py                     # Application FastAPI, /health, page d'accueil
│   ├── config.py                   # Configuration par variables d'environnement
│   ├── database.py                 # Moteur et sessions SQLAlchemy
│   ├── models.py                   # Modèle Task (SQLAlchemy)
│   ├── schemas.py                  # Schémas Pydantic
│   ├── routers/tasks.py            # Endpoints REST /api/tasks et /api/stats
│   └── static/                     # Interface web (HTML, CSS, JavaScript)
├── tests/                          # Tests pytest (37 tests)
├── docs/                           # Guide du runner, captures d'écran
├── livrables/                      # Rapport .docx et .pdf
├── rapport/                        # Générateur du rapport
├── Dockerfile                      # Image multi-étapes
├── docker-compose.yml              # Stack de développement
├── docker-compose.prod.yml         # Stack de production (image GHCR)
├── pyproject.toml                  # Configuration Ruff et pytest
├── requirements.txt                # Dépendances d'exécution
├── requirements-dev.txt            # Dépendances de développement/CI
└── .env.example                    # Modèle de variables d'environnement
```

---

## 4. Démarrage rapide

### 4.1 Avec Docker Compose (recommandé)

Prérequis : Docker Desktop (moteur Linux).

```bash
docker compose up -d --build
docker compose ps
```

L'application est disponible sur **http://localhost:8010** :

- interface web : <http://localhost:8010/>
- documentation API : <http://localhost:8010/docs>
- santé : <http://localhost:8010/health>

Pour arrêter la stack : `docker compose down` (ajouter `-v` pour supprimer les données).

### 4.2 En local avec Python

Prérequis : Python 3.12.

```bash
python -m venv .venv
# Windows : .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements-dev.txt

# Démarrage avec SQLite (base fichier taskflow.db)
uvicorn app.main:app --reload --port 8010
```

### 4.3 Variables d'environnement

| Variable | Défaut | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite+pysqlite:///./taskflow.db` | URL SQLAlchemy (PostgreSQL en Docker : `postgresql+psycopg://...`) |
| `APP_ENV` | `development` | Environnement (`development`, `production`, `test`) |
| `POSTGRES_USER` | `taskflow` | Utilisateur PostgreSQL (Compose) |
| `POSTGRES_PASSWORD` | `taskflow` (dev) | Mot de passe PostgreSQL |
| `POSTGRES_DB` | `taskflow` | Nom de la base |
| `APP_PORT` | `8010` | Port hôte de l'application |
| `IMAGE_TAG` | — | Image déployée par `docker-compose.prod.yml` (ex. `ghcr.io/.../taskflow-devops:sha-...`) |

---

## 5. API REST

| Méthode | Endpoint | Description | Codes |
|---|---|---|---|
| `GET` | `/health` | Santé de l'application et de la base | 200 |
| `GET` | `/api/tasks` | Lister les tâches (`status`, `priority`, `search`) | 200, 422 |
| `POST` | `/api/tasks` | Créer une tâche | 201, 422 |
| `GET` | `/api/tasks/{id}` | Détail d'une tâche | 200, 404 |
| `PATCH` | `/api/tasks/{id}` | Mise à jour partielle (titre, description, statut, priorité, échéance) | 200, 404, 422 |
| `DELETE` | `/api/tasks/{id}` | Supprimer une tâche | 204, 404 |
| `GET` | `/api/stats` | Statistiques globales (`total`, `todo`, `done`, `completion_rate`) | 200 |

Exemple :

```bash
curl -X POST http://localhost:8010/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Préparer la démonstration","priority":"high","due_date":"2027-01-15"}'
```

---

## 6. Tests et qualité

```bash
# Lint + formatage
ruff check .
ruff format --check .

# Tests + couverture
pytest --cov=app --cov-report=term-missing
```

- **37 tests** : création, validation, lecture, filtres, recherche, mise à jour partielle, suppression, statistiques, santé, assets statiques.
- **Couverture : 98,15 %** en intégration continue sur PostgreSQL 16 (99,07 % en local sur SQLite) ; seuil minimal imposé par le pipeline : **85 %**.
- En local, les tests utilisent SQLite en mémoire ; en CI, ils tournent sur un vrai service **PostgreSQL 16**.

---

## 7. Chaîne CI/CD

Le workflow [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) se déclenche sur `push` vers `main`, sur `pull_request` vers `main` et manuellement (`workflow_dispatch`).

| Job | Runner | Condition | Contenu |
|---|---|---|---|
| `lint` | `ubuntu-latest` | toujours | `ruff check`, `ruff format --check` |
| `test` | `ubuntu-latest` + service PostgreSQL 16 | après `lint` | `pytest` + couverture ≥ 85 %, publication de `coverage.xml` |
| `image` | `ubuntu-latest` | après `test` | build Docker (cache GHA), scan Trivy (`CRITICAL`, `HIGH`), publication du rapport |
| `publish` | `ubuntu-latest` | `main` uniquement | connexion GHCR, tags `sha-<commit>` et `latest`, push de l'image |
| `deploy` | `self-hosted` (Windows, `taskflow-deploy`) | `main` uniquement | `docker compose pull` + `up -d`, smoke test `/health`, état des conteneurs |

### Déploiement continu

Le job `deploy` s'exécute sur un **runner GitHub Actions self-hosted** installé sur la machine de déploiement (Windows + Docker Desktop). Il :

1. s'authentifie sur GHCR avec `GITHUB_TOKEN` ;
2. génère un fichier `.env.deploy` éphémère (tag d'image = commit SHA, mot de passe PostgreSQL) ;
3. tire l'image publiée et redémarre la stack `docker-compose.prod.yml` ;
4. vérifie `GET http://localhost:8010/health` (smoke test) et échoue le pipeline sinon.

Guide d'installation du runner : [`docs/RUNNER.md`](docs/RUNNER.md).

---

## 8. Captures d'écran

| | |
|---|---|
| ![Pipeline](docs/screenshots/02_pipeline_global.png) | ![Déploiement](docs/screenshots/07_deploy.png) |
| Vue d'ensemble du pipeline CI/CD | Job de déploiement continu (runner self-hosted) |

Toutes les captures commentées figurent dans le rapport (`livrables/`) et dans [`docs/screenshots/`](docs/screenshots/) : application, pipeline (5 jobs), lint, tests, build + Trivy, publication GHCR, déploiement, registre GHCR, Swagger UI, sorties terminal des tests, du scan et du déploiement, historique Git et page d'accueil du dépôt.

---

## 9. Historique de réalisation (commits)

| Étape | Commit | Contenu |
|---|---|---|
| 1 | `f51a230` — `chore: initialisation du dépôt et de l'outillage Python` | `.gitignore`, `.env.example`, `pyproject.toml`, dépendances |
| 2 | `28b4544` — `feat(api): API REST FastAPI de gestion de tâches` | Modèles, schémas, routeurs, `/health` |
| 3 | `5209f32` — `feat(ui): interface web TaskFlow (HTML, CSS, JavaScript)` | Interface responsive |
| 4 | `e7294a0` — `test: suite de tests pytest de l'API` | 37 tests, couverture 99,07 % en local |
| 5 | `e28dfaf` — `build(docker): conteneurisation multi-étapes et Docker Compose` | Dockerfile, compose dev/prod |
| 6 | `3f88dc5` — `ci: pipeline GitHub Actions (lint, tests PostgreSQL, scan Trivy, push GHCR)` | Jobs CI + publication |
| 7 | `d04a096` — `ci(cd): déploiement continu sur runner self-hosted` | Job deploy + guide runner |
| 8 | `09e16d2` — `ci: ne déclencher le pipeline que sur les changements de code` | Optimisation des déclencheurs (`paths-ignore`) ; run #3 vert (4 min 35 s) |
| 9 | `c2bf2ca` - `docs: README, captures commentées et guide de déploiement` | Documentation et captures |
| 10 | `docs(rapport): générateur et rapport final` | Rapport `.docx` / `.pdf` |

---

## 10. Auteur

**moramous-prog** — Master IGov, module Ingénierie DevOps (2026-2027).
