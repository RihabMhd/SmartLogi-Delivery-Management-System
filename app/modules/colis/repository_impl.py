from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.repository import ColisRepository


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