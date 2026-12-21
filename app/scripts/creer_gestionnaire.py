"""Crée le premier gestionnaire.

Usage : python -m app.scripts.creer_gestionnaire --email admin@smartlogi.ma
Le mot de passe est demandé au clavier (jamais écrit dans la commande).
"""
import argparse
import getpass
import sys

from email_validator import EmailNotValidError, validate_email

import app.models  # noqa: F401  (enregistre tous les modèles SQLAlchemy)
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository_impl import SqlAlchemyUtilisateurRepository


def main() -> int:
    parser = argparse.ArgumentParser(description="Créer le premier gestionnaire SmartLogi")
    parser.add_argument("--email", required=True)
    args = parser.parse_args()

    try:
        email = validate_email(args.email, check_deliverability=False).normalized.lower()
    except EmailNotValidError as e:
        print(f"Erreur : email invalide ({e})")
        return 1

    mot_de_passe = getpass.getpass("Mot de passe : ")
    if getpass.getpass("Confirmer le mot de passe : ") != mot_de_passe:
        print("Erreur : les deux mots de passe sont différents.")
        return 1
    if len(mot_de_passe) < 8:
        print("Erreur : le mot de passe doit faire au moins 8 caractères.")
        return 1
    if len(mot_de_passe.encode("utf-8")) > 72:
        print("Erreur : le mot de passe ne doit pas dépasser 72 octets (limite de bcrypt).")
        return 1

    db = SessionLocal()
    try:
        repository = SqlAlchemyUtilisateurRepository(db)
        if repository.chercher_par_email(email):
            print(f"Erreur : un compte existe déjà avec l'email {email}.")
            return 1
        repository.ajouter(
            Utilisateur(email=email, mot_de_passe_hash=hash_password(mot_de_passe), role=RoleUtilisateur.GESTIONNAIRE)
        )
        print(f"Gestionnaire {email} créé.")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
