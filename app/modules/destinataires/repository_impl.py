from app.modules.colis.models import Colis
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository

COLONNES_TRI = {
    "id": Destinataire.id,
    "nom": Destinataire.nom,
    "prenom": Destinataire.prenom,
    "email": Destinataire.email,
}


class SqlAlchemyDestinataireRepository(DestinataireRepository):
    def __init__(self, db: Session):
        self.db = db

    def chercher_par_id(self, destinataire_id: int) -> Destinataire | None:
        return self.db.get(Destinataire, destinataire_id)

    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[Destinataire], int]:
        requete = select(Destinataire)
        if q:
            motif = f"%{q}%"
            requete = requete.where(
                or_(
                    Destinataire.nom.ilike(motif),
                    Destinataire.prenom.ilike(motif),
                    Destinataire.email.ilike(motif),
                    Destinataire.telephone.ilike(motif),
                )
            )
        total = self.db.scalar(select(func.count()).select_from(requete.subquery()))
        requete = requete.order_by(COLONNES_TRI.get(sort, Destinataire.id))
        requete = requete.offset((page - 1) * size).limit(size)
        return list(self.db.scalars(requete).all()), total

    def ajouter(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def modifier(self, destinataire: Destinataire) -> Destinataire:
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def supprimer(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.commit()

    def a_des_colis(self, destinataire_id: int) -> bool:
        return self.db.scalar(select(Colis.id).where(Colis.id_destinataire == destinataire_id).limit(1)) is not None
