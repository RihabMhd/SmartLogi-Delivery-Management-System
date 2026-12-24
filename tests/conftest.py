"""Configuration des tests, lue automatiquement par pytest avant tout test.

Deux règles :
1. les tests utilisent la base séparée `smartlogi_test`, jamais la base de travail `smartlogi` ;
2. Groq n'est jamais appelé : le vrai client du modèle est remplacé par FauxClientIA.
"""
import os

# --- Les réglages DOIVENT être fixés AVANT d'importer l'application ------------------
# Les variables d'environnement passent avant le fichier .env : l'application (et Alembic)
# utiliseront donc la base de test. Le mot de passe de la base reste lu dans .env.
os.environ["DB_NAME"] = "smartlogi_test"
os.environ["JWT_SECRET_KEY"] = "cle-jwt-factice-pour-les-tests-uniquement"
os.environ["JWT_EXPIRE_MINUTES"] = "60"
os.environ["GROQ_API_KEY"] = "fausse-cle-groq"

from pathlib import Path  # noqa: E402

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

import app.models  # noqa: E402,F401
from app.core.config import settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.main import app as fastapi_app  # noqa: E402
from app.modules.chatbot.client_ia import ClientIA  # noqa: E402
from app.modules.chatbot.dependencies import get_client_ia  # noqa: E402
from app.modules.chatbot.exceptions import ChatbotIndisponible  # noqa: E402
from app.modules.clients.models import ClientExpediteur  # noqa: E402
from app.modules.livreurs.models import Livreur  # noqa: E402
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur  # noqa: E402
from app.modules.zones.models import Zone  # noqa: E402

# Filet de sécurité : si les variables ne sont pas prises en compte, on s'arrête
# au lieu de vider la vraie base.
assert settings.DB_NAME == "smartlogi_test", "Les tests doivent utiliser la base smartlogi_test !"

PASSWORD = "motdepasse123"


@pytest.fixture(scope="session")
def base_de_test():
    """Crée les tables une seule fois, avec les vraies migrations Alembic."""
    assert engine.url.database == "smartlogi_test"
    config = Config(str(Path(__file__).resolve().parent.parent / "alembic.ini"))
    command.upgrade(config, "head")
    yield
    engine.dispose()


@pytest.fixture
def base_vide(base_de_test):
    """Vide toutes les tables avant le test : chaque test part de zéro."""
    tables = ", ".join(f'"{t.name}"' for t in Base.metadata.sorted_tables)
    with engine.begin() as connexion:
        connexion.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


class FauxClientIA(ClientIA):
    """Répond toujours la même phrase, retient les messages reçus, peut simuler une panne."""

    def __init__(self):
        self.reponse = "Réponse de test."
        self.messages_recus: list[list[dict]] = []
        self.en_panne = False

    def envoyer(self, messages: list[dict]) -> str:
        self.messages_recus.append(messages)
        if self.en_panne:
            raise ChatbotIndisponible()
        return self.reponse


@pytest.fixture
def faux_ia():
    faux = FauxClientIA()
    fastapi_app.dependency_overrides[get_client_ia] = lambda: faux
    yield faux
    fastapi_app.dependency_overrides.pop(get_client_ia, None)


@pytest.fixture
def client(base_vide, faux_ia):
    """Client HTTP de test. Les tests unitaires ne l'utilisent pas : ils n'ouvrent pas la base."""
    with TestClient(fastapi_app) as test_client:
        yield test_client


# ----- Outils -------------------------------------------------------------------------
def creer_compte(role: RoleUtilisateur, email: str, password: str = PASSWORD, *,
                 id_livreur: int | None = None, id_client_expediteur: int | None = None) -> int:
    """Crée un compte directement en base. Renvoie son id."""
    with SessionLocal() as db:
        utilisateur = Utilisateur(
            email=email.lower(),
            mot_de_passe_hash=hash_password(password),
            role=role,
            id_livreur=id_livreur,
            id_client_expediteur=id_client_expediteur,
        )
        db.add(utilisateur)
        db.commit()
        return utilisateur.id


def se_connecter(client: TestClient, email: str, password: str = PASSWORD) -> dict:
    """Se connecte et renvoie l'en-tête Authorization."""
    reponse = client.post("/auth/login", data={"username": email, "password": password})
    assert reponse.status_code == 200, reponse.text
    return {"Authorization": f"Bearer {reponse.json()['access_token']}"}


def creer_zone(nom: str = "Casablanca Centre", code_postal: str = "20000") -> int:
    with SessionLocal() as db:
        zone = Zone(nom=nom, code_postal=code_postal)
        db.add(zone)
        db.commit()
        return zone.id


def creer_livreur(id_zone: int, nom: str = "Alami") -> int:
    with SessionLocal() as db:
        livreur = Livreur(nom=nom, prenom="Karim", telephone="0600000000", vehicule="Moto", id_zone=id_zone)
        db.add(livreur)
        db.commit()
        return livreur.id


def creer_fiche_client(email: str = "client@example.com") -> int:
    with SessionLocal() as db:
        fiche = ClientExpediteur(nom="Bennani", prenom="Sara", email=email,
                                 telephone="0611111111", adresse="12 rue des Fleurs")
        db.add(fiche)
        db.commit()
        return fiche.id
