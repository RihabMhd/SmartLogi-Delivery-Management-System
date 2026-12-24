"""Tests d'intégration : à travers l'API, sur la base de test, avec le faux modèle."""
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings
from app.core.security import ALGORITHME
from app.modules.utilisateurs.models import RoleUtilisateur
from tests.conftest import (
    PASSWORD,
    creer_compte,
    creer_fiche_client,
    creer_livreur,
    creer_zone,
    se_connecter,
)

DESTINATAIRE = {
    "nom": "Idrissi",
    "prenom": "Omar",
    "email": "omar@example.com",
    "telephone": "0622222222",
    "adresse": "5 avenue Hassan II",
}


# ---- Les 4 tests d'intégration obligatoires ------------------------------------------
def test_connexion_reussie_renvoie_un_jeton(client):
    # Préparer
    creer_compte(RoleUtilisateur.GESTIONNAIRE, "admin@smartlogi.ma")
    # Agir
    reponse = client.post("/auth/login", data={"username": "admin@smartlogi.ma", "password": PASSWORD})
    # Vérifier
    assert reponse.status_code == 200
    corps = reponse.json()
    assert corps["token_type"] == "bearer"
    payload = jwt.decode(corps["access_token"], settings.JWT_SECRET_KEY, algorithms=[ALGORITHME])
    assert payload["role"] == "GESTIONNAIRE"
    duree = datetime.fromtimestamp(payload["exp"], timezone.utc) - datetime.fromtimestamp(
        payload["iat"], timezone.utc
    )
    assert duree == timedelta(minutes=60)


def test_route_de_gestion_sans_jeton_renvoie_401(client):
    # Agir
    reponse = client.get("/clients")
    # Vérifier
    assert reponse.status_code == 401


def test_livreur_sur_la_route_dun_autre_livreur_renvoie_403(client):
    # Préparer
    zone = creer_zone()
    livreur_1 = creer_livreur(zone, nom="Alami")
    livreur_2 = creer_livreur(zone, nom="Tazi")
    creer_compte(RoleUtilisateur.LIVREUR, "livreur1@smartlogi.ma", id_livreur=livreur_1)
    headers = se_connecter(client, "livreur1@smartlogi.ma")
    # Agir
    chez_un_autre = client.get(f"/livreurs/{livreur_2}/colis", headers=headers)
    chez_lui = client.get(f"/livreurs/{livreur_1}/colis", headers=headers)
    # Vérifier
    assert chez_un_autre.status_code == 403
    assert chez_lui.status_code == 200


def test_chatbot_renvoie_503_quand_le_modele_est_en_panne(client, faux_ia):
    # Préparer
    faux_ia.en_panne = True
    # Agir
    reponse = client.post("/chatbot/messages", json={"question": "Que veut dire ENSTOCK ?"})
    # Vérifier
    assert reponse.status_code == 503
    assert len(faux_ia.messages_recus) == 1  # le modèle a bien été appelé
    assert "gsk_" not in reponse.text


# ---- Tests conseillés ----------------------------------------------------------------
def test_mauvais_mot_de_passe_et_email_inconnu_donnent_le_meme_message(client):
    creer_compte(RoleUtilisateur.GESTIONNAIRE, "admin@smartlogi.ma")
    mauvais = client.post("/auth/login", data={"username": "admin@smartlogi.ma", "password": "xxxxxxxxxx"})
    inconnu = client.post("/auth/login", data={"username": "personne@smartlogi.ma", "password": PASSWORD})
    assert mauvais.status_code == inconnu.status_code == 401
    assert mauvais.json()["error"]["message"] == inconnu.json()["error"]["message"]


def test_client_sur_une_route_de_gestion_renvoie_403(client):
    fiche = creer_fiche_client()
    creer_compte(RoleUtilisateur.CLIENT, "client@example.com", id_client_expediteur=fiche)
    headers = se_connecter(client, "client@example.com")
    assert client.get("/clients", headers=headers).status_code == 403
    assert client.get("/zones", headers=headers).status_code == 200


def test_suivi_public_et_chatbot_sans_donnee_personnelle(client, faux_ia):
    # Préparer : un client crée un destinataire puis un colis
    zone = creer_zone()
    fiche = creer_fiche_client()
    creer_compte(RoleUtilisateur.CLIENT, "client@example.com", id_client_expediteur=fiche)
    headers = se_connecter(client, "client@example.com")
    destinataire = client.post("/destinataires", json=DESTINATAIRE, headers=headers)
    assert destinataire.status_code == 201, destinataire.text
    colis = client.post(
        f"/clients/{fiche}/colis",
        headers=headers,
        json={
            "description": "Livre",
            "poids": 1.5,
            "ville_destination": "Rabat",
            "id_destinataire": destinataire.json()["id"],
            "id_zone": zone,
        },
    )
    assert colis.status_code == 201, colis.text
    numero = colis.json()["numero_suivi"]

    # Le suivi est public (aucun en-tête) et ne contient aucun commentaire
    suivi = client.get(f"/suivi/{numero}")
    assert suivi.status_code == 200
    assert [e["statut"] for e in suivi.json()["etapes"]] == ["CREE"]
    assert "commentaire" not in suivi.text

    # Le chatbot reçoit le contexte du colis, sans donnée personnelle
    reponse = client.post("/chatbot/messages", json={"question": "Où est mon colis ?", "numero_suivi": numero})
    assert reponse.status_code == 200
    envoye = str(faux_ia.messages_recus[-1])
    assert numero in envoye and "CREE" in envoye
    for donnee in ("Idrissi", "Omar", "omar@example.com", "0622222222", "5 avenue Hassan II"):
        assert donnee not in envoye

    # Numéro inconnu : 404, et le modèle n'est pas appelé une 2e fois
    inconnu = client.post(
        "/chatbot/messages", json={"question": "Où est mon colis ?", "numero_suivi": "SL-00000000-XXXXXXXX"}
    )
    assert inconnu.status_code == 404
    assert len(faux_ia.messages_recus) == 1
    # Question vide : 422
    assert client.post("/chatbot/messages", json={"question": "   "}).status_code == 422


def test_gestion_des_comptes_regles(client):
    zone = creer_zone()
    livreur = creer_livreur(zone)
    admin_id = creer_compte(RoleUtilisateur.GESTIONNAIRE, "admin@smartlogi.ma")
    headers = se_connecter(client, "admin@smartlogi.ma")

    def creer(**champs):
        return client.post("/utilisateurs", headers=headers, json=champs)

    base = {"email": "Livreur@SmartLogi.ma", "mot_de_passe": PASSWORD, "role": "LIVREUR", "id_livreur": livreur}
    ok = creer(**base)
    assert ok.status_code == 201, ok.text
    assert ok.json()["email"] == "livreur@smartlogi.ma"  # enregistré en minuscules
    assert "mot_de_passe" not in ok.text and "hash" not in ok.text
    assert creer(**{**base, "email": "livreur@smartlogi.ma"}).status_code == 409  # email déjà pris
    assert creer(**{**base, "email": "autre@smartlogi.ma"}).status_code == 409  # fiche déjà liée
    assert creer(**{**base, "email": "c@smartlogi.ma", "mot_de_passe": "court"}).status_code == 422
    assert creer(email="d@smartlogi.ma", mot_de_passe=PASSWORD, role="CLIENT", id_livreur=livreur).status_code == 422
    assert creer(email="e@smartlogi.ma", mot_de_passe=PASSWORD, role="LIVREUR", id_livreur=999).status_code == 404

    assert client.delete(f"/utilisateurs/{admin_id}", headers=headers).status_code == 409  # son propre compte
    assert client.delete(f"/livreurs/{livreur}", headers=headers).status_code == 409  # fiche liée à un compte
    compte_id = ok.json()["id"]
    assert client.delete(f"/utilisateurs/{compte_id}", headers=headers).status_code == 204
    assert client.get(f"/utilisateurs/{compte_id}", headers=headers).status_code == 404
    assert client.delete(f"/livreurs/{livreur}", headers=headers).status_code == 204


def test_jeton_dun_compte_supprime_est_refuse(client):
    creer_compte(RoleUtilisateur.GESTIONNAIRE, "admin@smartlogi.ma")
    autre = creer_compte(RoleUtilisateur.GESTIONNAIRE, "autre@smartlogi.ma")
    headers_autre = se_connecter(client, "autre@smartlogi.ma")
    headers_admin = se_connecter(client, "admin@smartlogi.ma")
    assert client.delete(f"/utilisateurs/{autre}", headers=headers_admin).status_code == 204
    assert client.get("/auth/me", headers=headers_autre).status_code == 401
