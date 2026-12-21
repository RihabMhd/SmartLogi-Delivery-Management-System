from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository


class SqlAlchemyUtilisateurRepository(UtilisateurRepository):
    def __init__(self, db: Session):
        self.db = db

    def ajouter(self, utilisateur: Utilisateur) -> Utilisateur:
        self.db.add(utilisateur)
        self.db.commit()
        self.db.refresh(utilisateur)
        return utilisateur

    def chercher_par_id(self, utilisateur_id: int) -> Utilisateur | None:
        return self.db.get(Utilisateur, utilisateur_id)

    def chercher_par_email(self, email: str) -> Utilisateur | None:
        requete = select(Utilisateur).where(Utilisateur.email == email.strip().lower())
        return self.db.execute(requete).scalar_one_or_none()
