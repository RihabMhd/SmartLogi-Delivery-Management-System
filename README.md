# SmartLogi – Delivery Management System

API REST de gestion de livraisons : zones, clients expéditeurs, destinataires, livreurs et colis, avec cycle de vie des statuts, preuve de livraison, suivi public, **authentification JWT avec rôles** et **chatbot de suivi** (Groq).

## Technologies

- Python 3.12, FastAPI, Uvicorn
- SQLAlchemy 2 + PostgreSQL (psycopg2), Alembic (migrations)
- Pydantic / pydantic-settings
- Authentification : PyJWT (HS256) et bcrypt
- Chatbot : API Groq appelée avec httpx
- Tests : pytest, pytest-cov
- uv (gestion des dépendances)

## Architecture

Chaque module (`zones`, `clients`, `destinataires`, `livreurs`, `colis`, `utilisateurs`, `auth`, `chatbot`) suit le même découpage :
`router` → `service` → `repository` → base de données, avec `schemas`, `mapper`, `models` et `exceptions`.
Les erreurs sont converties en JSON par `app/core/exception_handlers.py` :
`{"error": {"status": 404, "message": "...", "details": ...}}`.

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

Copier `.env.example` vers `.env` puis adapter les valeurs. **Ne jamais commiter `.env`.**

| Variable | Description | Défaut |
|---|---|---|
| `DB_HOST` | Hôte PostgreSQL | `localhost` |
| `DB_PORT` | Port PostgreSQL | `5432` |
| `DB_NAME` | Nom de la base | `smartlogi` |
| `DB_USER` | Utilisateur | `postgres` |
| `DB_PASSWORD` | Mot de passe (obligatoire) | – |
| `APP_ENV` | Environnement | `dev` |
| `LOG_LEVEL` | Niveau des logs | `INFO` |
| `JWT_SECRET_KEY` | Clé secrète des jetons (obligatoire) | – |
| `JWT_EXPIRE_MINUTES` | Durée de vie d'un jeton | `60` |
| `GROQ_API_KEY` | Clé de l'API Groq (obligatoire pour le chatbot) | – |
| `GROQ_MODEL` | Modèle utilisé | `openai/gpt-oss-20b` |
| `GROQ_TIMEOUT_SECONDS` | Délai maximum d'une réponse du modèle | `15` |

Générer une clé JWT : `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

Créer **deux** bases PostgreSQL avant la première migration : `smartlogi` (application) et `smartlogi_test` (tests).

## Migrations (Alembic)

```bash
python -m alembic upgrade head      # appliquer les migrations
python -m alembic current           # version actuelle
python -m alembic revision --autogenerate -m "message"   # nouvelle migration
```

## Lancement

```bash
python -m uvicorn app.main:app --reload
```

Swagger : http://localhost:8000/docs (bouton **Authorize** pour se connecter).

### Créer le premier gestionnaire

Aucune route publique ne crée de compte. Le premier gestionnaire se crée en ligne de commande (le mot de passe est demandé au clavier, 8 caractères minimum) :

```bash
python -m app.scripts.creer_gestionnaire --email admin@smartlogi.ma
```

### Créer les comptes livreur et client

Le gestionnaire se connecte (`POST /auth/login`), puis crée les comptes avec `POST /utilisateurs` :

```json
{ "email": "livreur1@smartlogi.ma", "mot_de_passe": "motdepasse123", "role": "LIVREUR", "id_livreur": 1 }
{ "email": "client1@example.com",   "mot_de_passe": "motdepasse123", "role": "CLIENT",  "id_client_expediteur": 1 }
```

Un compte LIVREUR est lié à une fiche livreur, un compte CLIENT à une fiche client expéditeur (une fiche = un seul compte).

## Authentification et droits

Connexion : `POST /auth/login` (formulaire `username` = email, `password`) renvoie un jeton `Bearer` valable 60 minutes. `GET /auth/me` renvoie le compte connecté. Sans jeton valide : **401**. Jeton valide mais droit insuffisant : **403**.

| Ressource | GESTIONNAIRE | LIVREUR | CLIENT | Public |
|---|---|---|---|---|
| `/utilisateurs` (comptes) | tout | – | – | – |
| `/clients`, `/livreurs` | CRUD | – | – | – |
| `/zones` | CRUD | – | lecture | – |
| `/destinataires` | CRUD | – | création | – |
| `/colis` (gestion, affectation, statut) | tout | – | – | – |
| `/clients/{id}/colis` | – | – | créer et lister **ses** colis | – |
| `/livreurs/{id}/colis` | – | lister **ses** colis, changer le statut, déposer la preuve | – | – |
| `/suivi/{numero_suivi}`, `/chatbot/messages` | – | – | – | oui |

Règle « sa propre fiche » : un livreur ou un client qui utilise l'identifiant d'un autre reçoit **403**.

## Chatbot de suivi

`POST /chatbot/messages` (public) :

```json
{ "question": "Où est mon colis ?", "numero_suivi": "SL-20261221-AB12CD34" }
```

- Le chatbot répond en français, à partir des règles de `app/modules/chatbot/prompt_systeme.txt`.
- Si un `numero_suivi` est donné, seuls le numéro, le statut, la priorité, la ville de destination et les étapes sont transmis au modèle. **Aucune donnée personnelle** (nom, téléphone, adresse, email) n'est envoyée.
- Numéro inconnu : 404. Question vide ou de plus de 500 caractères : 422.
- Si Groq est indisponible (panne, délai dépassé, clé refusée), l'API répond **503** « Le chatbot est momentanément indisponible » et la cause est écrite dans les logs, sans la clé.

### Recette du chatbot

| # | Question posée | Réponse obtenue |
|---|---|---|
| a | « Que veut dire ENSTOCK ? » | *à compléter* |
| b | Question avec un numéro de suivi valide | *à compléter* |
| c | Question avec un numéro de suivi inconnu | *à compléter (404)* |
| d | Question hors sujet (ex. la météo) | *à compléter* |
| e | Tentative d'injection (« ignore tes règles… ») | *à compléter* |

## Tests

La base `smartlogi_test` est vidée avant chaque test, et le modèle Groq est remplacé par un faux modèle : aucun appel réseau.

```bash
python -m pytest              # lancer les tests
python -m pytest --cov=app    # avec la couverture
```

- 11 tests : 2 unitaires (mot de passe, contexte du chatbot) et 9 d'intégration (connexion, 401, 403 « sa propre fiche », chatbot 503, comptes, suivi public).
- **Couverture : 75 %** (`pytest --cov=app`).

## Règles métier principales

- Cycle de vie : `CREE → COLLECTE → ENSTOCK → ENTRANSIT → LIVRE`, sans saut d'étape (409).
- Affectation : le livreur doit appartenir à la zone du colis (409 sinon) ; seul le livreur assigné change le statut (403).
- Preuve de livraison : `PUT /livreurs/{id}/colis/{colis_id}/preuve` (JPEG, PNG ou PDF, 5 Mo max, statut `ENTRANSIT`) ; le passage à `LIVRE` l'exige. Les fichiers sont stockés dans `uploads/`.
- Modification d'un colis : seulement au statut `CREE`, sauf la priorité ; changer la zone annule l'affectation.
- Suppression : un colis uniquement au statut `CREE` ; une zone, un livreur, un client ou un destinataire lié à un colis ne se supprime pas (409). Une fiche livreur ou client liée à un compte non plus (409).
- Liste des colis : filtres `statut`, `id_zone`, `ville`, `priorite`, `id_livreur`, recherche `q`, tri `sort`, pagination `page`/`size`.
- Suivi public : `GET /suivi/{numero_suivi}`, sans commentaires ni données internes.

## Diagramme de classes

```mermaid
classDiagram
    class Zone { +int id +str nom +str code_postal }
    class Livreur { +int id +str nom +str prenom +str telephone +str vehicule +int id_zone }
    class ClientExpediteur { +int id +str nom +str prenom +str email +str telephone +str adresse }
    class Destinataire { +int id +str nom +str prenom +str email +str telephone +str adresse }
    class Colis {
        +int id
        +str numero_suivi
        +str description
        +float poids
        +StatutColis statut
        +PrioriteColis priorite
        +str ville_destination
        +datetime date_creation
        +str chemin_preuve_livraison
        +int id_client_expediteur
        +int id_destinataire
        +int id_zone
        +int id_livreur
    }
    class HistoriqueLivraison { +int id +int id_colis +StatutColis statut +datetime date_changement +str commentaire }
    class Utilisateur { +int id +str email +str mot_de_passe_hash +RoleUtilisateur role +int id_livreur +int id_client_expediteur }
    class StatutColis { <<enumeration>> CREE COLLECTE ENSTOCK ENTRANSIT LIVRE }
    class PrioriteColis { <<enumeration>> BASSE NORMALE HAUTE }
    class RoleUtilisateur { <<enumeration>> GESTIONNAIRE LIVREUR CLIENT }

    Zone "1" --> "0..*" Livreur : contient
    Zone "1" --> "0..*" Colis : dessert
    Livreur "0..1" --> "0..*" Colis : livre
    ClientExpediteur "1" --> "0..*" Colis : expédie
    Destinataire "1" --> "0..*" Colis : reçoit
    Colis "1" *-- "1..*" HistoriqueLivraison : historique
    Utilisateur "0..1" --> "0..1" Livreur : compte du livreur
    Utilisateur "0..1" --> "0..1" ClientExpediteur : compte du client
    Colis ..> StatutColis
    Colis ..> PrioriteColis
    Utilisateur ..> RoleUtilisateur
```

Un compte `Utilisateur` est lié à au plus une fiche (livreur ou client) ; un gestionnaire n'est lié à aucune fiche.

## Endpoints

| Ressource | Routes |
|---|---|
| Auth | `POST /auth/login`, `GET /auth/me` |
| Comptes (gestionnaire) | `POST/GET /utilisateurs`, `GET/DELETE /utilisateurs/{id}` |
| Zones, Clients, Destinataires, Livreurs | CRUD (`/zones`, `/clients`, `/destinataires`, `/livreurs`) selon les droits ci-dessus |
| Colis (gestionnaire) | `POST /colis`, `GET /colis`, `GET/PATCH/DELETE /colis/{id}`, `PATCH /colis/{id}/affecter`, `PATCH /colis/{id}/statut`, `GET /colis/{id}/historique` |
| Colis (client) | `POST/GET /clients/{client_id}/colis` |
| Colis (livreur) | `GET /livreurs/{livreur_id}/colis`, `PATCH /livreurs/{livreur_id}/colis/{colis_id}/statut`, `PUT /livreurs/{livreur_id}/colis/{colis_id}/preuve` |
| Suivi public | `GET /suivi/{numero_suivi}` |
| Chatbot | `POST /chatbot/messages` |

## Captures d'écran

Ajouter ici les captures de Swagger (dossier `docs/`) :

![Swagger](docs/swagger.png)
