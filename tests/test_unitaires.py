"""Tests unitaires : pas de base de données, pas d'API."""
from datetime import datetime, timezone

from app.core.security import hash_password, verify_password
from app.modules.chatbot.service import construire_contexte
from app.modules.colis.enums import PrioriteColis, StatutColis
from app.modules.colis.schemas import EtapeSuivi, SuiviRead


def test_mot_de_passe_hache_et_verifie():
    # Préparer
    mot_de_passe = "motdepasse123"
    # Agir
    hache = hash_password(mot_de_passe)
    # Vérifier
    assert hache != mot_de_passe
    assert verify_password(mot_de_passe, hache) is True
    assert verify_password("mauvais-mot-de-passe", hache) is False


def test_construire_contexte_sans_donnee_personnelle():
    # Préparer : un suivi fabriqué à la main
    date = datetime(2026, 12, 21, 9, 30, tzinfo=timezone.utc)
    suivi = SuiviRead(
        numero_suivi="SL-20261221-AB12CD34",
        statut=StatutColis.ENSTOCK,
        priorite=PrioriteColis.HAUTE,
        ville_destination="Rabat",
        date_creation=date,
        etapes=[
            EtapeSuivi(statut=StatutColis.CREE, date_changement=date),
            EtapeSuivi(statut=StatutColis.COLLECTE, date_changement=date),
            EtapeSuivi(statut=StatutColis.ENSTOCK, date_changement=date),
        ],
    )
    # Agir
    contexte = construire_contexte(suivi)
    # Vérifier : le numéro, le statut et la ville y sont
    assert "SL-20261221-AB12CD34" in contexte
    assert "ENSTOCK" in contexte
    assert "Rabat" in contexte
    # Vérifier : aucune donnée personnelle
    for interdit in ("@", "adresse", "téléphone", "telephone", "commentaire"):
        assert interdit not in contexte.lower()
