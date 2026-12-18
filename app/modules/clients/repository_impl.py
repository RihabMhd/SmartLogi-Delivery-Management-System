from app.modules.colis.models import Colis
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.clients.models import ClientExpediteur
from app.modules.clients.repository import ClientRepository

COLONNES_TRI = {
    "id": ClientExpediteur.id,
    "nom": ClientExpediteur.nom,
    "prenom": ClientExpediteur.prenom,
    "email": ClientExpediteur.email,
}


class SqlAlchemyClientRepository(ClientRepository):
    def __init__(self, db: Session):
        self.db = db

    def chercher_par_id(self, client_id: int) -> ClientExpediteur | None:
        return self.db.get(ClientExpediteur, client_id)

    def chercher_par_email(self, email: str) -> ClientExpediteur | None:
        requete = select(ClientExpediteur).where(ClientExpediteur.email == email)
        return self.db.execute(requete).scalar_one_or_none()

    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[ClientExpediteur], int]:
        requete = select(ClientExpediteur)
        if q:
            motif = f"%{q}%"
            requete = requete.where(
                or_(
                    ClientExpediteur.nom.ilike(motif),
                    ClientExpediteur.prenom.ilike(motif),
                    ClientExpediteur.email.ilike(motif),
                    ClientExpediteur.telephone.ilike(motif),
                )
            )
        total = self.db.scalar(select(func.count()).select_from(requete.subquery()))
        requete = requete.order_by(COLONNES_TRI.get(sort, ClientExpediteur.id))
        requete = requete.offset((page - 1) * size).limit(size)
        return list(self.db.scalars(requete).all()), total

    def ajouter(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def modifier(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.commit()
        self.db.refresh(client)
        return client

    def supprimer(self, client: ClientExpediteur) -> None:
        self.db.delete(client)
        self.db.commit()

    def a_des_colis(self, client_id: int) -> bool:
        return self.db.scalar(select(Colis.id).where(Colis.id_client_expediteur == client_id).limit(1)) is not None
