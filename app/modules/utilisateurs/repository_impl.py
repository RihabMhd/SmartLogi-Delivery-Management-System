from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository

COLONNES_TRI = {
    "id": Utilisateur.id,
    "email": Utilisateur.email,
    "role": Utilisateur.role,
    "date_creation": Utilisateur.date_creation,
}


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

    def chercher_par_livreur(self, livreur_id: int) -> Utilisateur | None:
        return self.db.execute(select(Utilisateur).where(Utilisateur.id_livreur == livreur_id)).scalar_one_or_none()

    def chercher_par_client(self, client_id: int) -> Utilisateur | None:
        requete = select(Utilisateur).where(Utilisateur.id_client_expediteur == client_id)
        return self.db.execute(requete).scalar_one_or_none()

    def lister(
        self, role: RoleUtilisateur | None = None, page: int = 1, size: int = 10, sort: str = "id"
    ) -> tuple[list[Utilisateur], int]:
        requete = select(Utilisateur)
        if role is not None:
            requete = requete.where(Utilisateur.role == role)
        total = self.db.scalar(select(func.count()).select_from(requete.subquery()))
        requete = requete.order_by(COLONNES_TRI.get(sort, Utilisateur.id)).offset((page - 1) * size).limit(size)
        return list(self.db.scalars(requete).all()), total

    def supprimer(self, utilisateur: Utilisateur) -> None:
        self.db.delete(utilisateur)
        self.db.commit()
