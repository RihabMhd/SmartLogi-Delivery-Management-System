from app.modules.colis.enums import StatutColis
from app.modules.colis.models import Colis
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository

COLONNES_TRI = {
    "id": Livreur.id,
    "nom": Livreur.nom,
    "prenom": Livreur.prenom,
    "id_zone": Livreur.id_zone,
}


class SqlAlchemyLivreurRepository(LivreurRepository):
    def __init__(self, db: Session):
        self.db = db

    def chercher_par_id(self, livreur_id: int) -> Livreur | None:
        return self.db.get(Livreur, livreur_id)

    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[Livreur], int]:
        requete = select(Livreur)
        if q:
            motif = f"%{q}%"
            requete = requete.where(
                or_(
                    Livreur.nom.ilike(motif),
                    Livreur.prenom.ilike(motif),
                    Livreur.telephone.ilike(motif),
                    Livreur.vehicule.ilike(motif),
                )
            )
        total = self.db.scalar(select(func.count()).select_from(requete.subquery()))
        requete = requete.order_by(COLONNES_TRI.get(sort, Livreur.id))
        requete = requete.offset((page - 1) * size).limit(size)
        return list(self.db.scalars(requete).all()), total

    def ajouter(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def modifier(self, livreur: Livreur) -> Livreur:
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def supprimer(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.commit()

    def a_des_colis(self, livreur_id: int) -> bool:
        return self.db.scalar(select(Colis.id).where(Colis.id_livreur == livreur_id).limit(1)) is not None

    def a_colis_non_livres(self, livreur_id: int) -> bool:
        requete = select(Colis.id).where(Colis.id_livreur == livreur_id, Colis.statut != StatutColis.LIVRE).limit(1)
        return self.db.scalar(requete) is not None
