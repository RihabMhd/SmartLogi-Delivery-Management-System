from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.repository import ColisRepository


COLONNES_TRI = {
    "id": Colis.id,
    "date_creation": Colis.date_creation,
    "poids": Colis.poids,
    "statut": Colis.statut,
    "priorite": Colis.priorite,
}


class SqlAlchemyColisRepository(ColisRepository):
    def __init__(self, db: Session):
        self.db = db

    def chercher_par_id(self, colis_id: int) -> Colis | None:
        return self.db.get(Colis, colis_id)

    def ajouter(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()  
        return colis

    def ajouter_historique(self, ligne: HistoriqueLivraison) -> None:
        self.db.add(ligne)

    def lister_historique(self, colis_id: int) -> list[HistoriqueLivraison]:
        requete = (
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.id_colis == colis_id)
            .order_by(HistoriqueLivraison.date_changement, HistoriqueLivraison.id)
        )
        return list(self.db.scalars(requete).all())

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
        
    def lister_par_client(self, client_id: int) -> list[Colis]:
        return list(self.db.scalars(select(Colis).where(Colis.id_client_expediteur == client_id).order_by(Colis.id)).all())

    def lister_par_livreur(self, livreur_id: int) -> list[Colis]:
        return list(self.db.scalars(select(Colis).where(Colis.id_livreur == livreur_id).order_by(Colis.id)).all())


    def lister(self, statut, id_zone, ville, priorite, id_livreur, q, page, size, sort):
        requete = select(Colis)
        if statut is not None:
            requete = requete.where(Colis.statut == statut)
        if id_zone is not None:
            requete = requete.where(Colis.id_zone == id_zone)
        if ville is not None:
            requete = requete.where(Colis.ville_destination.ilike(ville))
        if priorite is not None:
            requete = requete.where(Colis.priorite == priorite)
        if id_livreur is not None:
            requete = requete.where(Colis.id_livreur == id_livreur)
        if q:
            motif = f"%{q}%"
            requete = requete.where(
                or_(
                    Colis.numero_suivi.ilike(motif),
                    Colis.description.ilike(motif),
                    Colis.ville_destination.ilike(motif),
                )
            )
        total = self.db.scalar(select(func.count()).select_from(requete.subquery()))
        requete = requete.order_by(COLONNES_TRI.get(sort, Colis.id))
        requete = requete.offset((page - 1) * size).limit(size)
        return list(self.db.scalars(requete).all()), total

    def chercher_par_numero(self, numero: str) -> Colis | None:
        return self.db.scalar(select(Colis).where(Colis.numero_suivi == numero))

    def supprimer(self, colis: Colis) -> None:
        self.db.execute(delete(HistoriqueLivraison).where(HistoriqueLivraison.id_colis == colis.id))
        self.db.expire(colis, ["historique"])
        self.db.delete(colis)
