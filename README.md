# SmartLogi – Delivery Management System

API REST de gestion de livraisons : zones, clients expéditeurs, destinataires, livreurs et colis, avec cycle de vie des statuts, preuve de livraison et suivi public.

## Technologies

- Python 3.12, FastAPI, Uvicorn
- SQLAlchemy 2 + PostgreSQL (psycopg2)
- Alembic (migrations)
- Pydantic / pydantic-settings
- uv (gestion des dépendances)

## Architecture

Chaque module (`zones`, `clients`, `destinataires`, `livreurs`, `colis`) suit le même découpage :
`router` → `service` → `repository` → base de données, avec `schemas`, `mapper`, `models` et `exceptions`.
Les erreurs métier sont converties en réponses JSON par `app/core/exception_handlers.py`.

## Installation

Prérequis : Python 3.12+, PostgreSQL, [uv](https://docs.astral.sh/uv/).

```bash
git clone <url-du-depot>
cd SmartLogi-Delivery-Management-System
uv sync
```

Avec pip :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

## Configuration

Copier `.env.example` vers `.env` puis adapter les valeurs :

| Variable | Description | Défaut |
|---|---|---|
| `DB_HOST` | Hôte PostgreSQL | `localhost` |
| `DB_PORT` | Port PostgreSQL | `5432` |
| `DB_NAME` | Nom de la base | `smartlogi` |
| `DB_USER` | Utilisateur | `postgres` |
| `DB_PASSWORD` | Mot de passe (obligatoire) | – |
| `APP_ENV` | Environnement | `dev` |
| `LOG_LEVEL` | Niveau des logs | `INFO` |

Créer la base de données `smartlogi` avant la première migration.

## Migrations (Alembic)

```bash
uv run alembic upgrade head      # appliquer les migrations
uv run alembic revision --autogenerate -m "message"   # nouvelle migration
uv run alembic current           # version actuelle
```

## Lancement

```bash
uv run uvicorn app.main:app --reload
```

Swagger : http://localhost:8000/docs

## Règles métier principales

- Cycle de vie : `CREE → COLLECTE → ENSTOCK → ENTRANSIT → LIVRE`, sans saut d'étape (409).
- Affectation : le livreur doit appartenir à la zone du colis ; seul le livreur assigné change le statut (403).
- Preuve de livraison : `POST /colis/{id}/preuve` (JPEG, PNG ou PDF, 5 Mo max, statut `ENTRANSIT`) ; le passage à `LIVRE` l'exige. Les fichiers sont stockés dans `uploads/`.
- Modification d'un colis : seulement au statut `CREE`, sauf la priorité ; changer la zone annule l'affectation.
- Suppression : un colis uniquement au statut `CREE` ; une zone, un livreur, un client ou un destinataire lié à un colis (ou une zone avec des livreurs) ne se supprime pas (409).
- Zone d'un livreur : modification refusée s'il a des colis non livrés (409).
- Liste des colis : filtres `statut`, `id_zone`, `ville`, `priorite`, `id_livreur`, recherche `q`, tri `sort`, pagination `page`/`size`.
- Suivi public : `GET /suivi/{numero_suivi}`, sans données internes.

## Endpoints

| Ressource | Routes |
|---|---|
| Zones, Clients, Destinataires, Livreurs | CRUD (`/zones`, `/clients`, `/destinataires`, `/livreurs`) |
| Colis | `POST /colis`, `GET /colis`, `GET/PATCH/DELETE /colis/{id}`, `PATCH /colis/{id}/affecter`, `PATCH /colis/{id}/statut`, `POST /colis/{id}/preuve`, `GET /colis/{id}/historique`, `GET /colis/client/{id}`, `GET /colis/livreur/{id}` |
| Suivi public | `GET /suivi/{numero_suivi}` |

## Captures d'écran

Ajouter ici les captures de Swagger (dossier `docs/`) :

![Swagger](docs/swagger.png)
