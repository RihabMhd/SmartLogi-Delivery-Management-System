from app.modules.livreurs.models import Livreur
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.models import Zone
from sqlalchemy.orm import Session
from app.modules.colis.models import Colis
from sqlalchemy import select, or_, func

COLONNES_TRI = {
    "id": Zone.id,
    "nom": Zone.nom,
    "code_postal": Zone.code_postal,
}

class SqlAlchemyZoneRepository(ZoneRepository):
    def __init__(self, db: Session):
        self.db = db
        
    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[Zone], int]:
        requete = select(Zone)
        if q:
            motif = f"%{q}%"
            requete = requete.where(or_(Zone.nom.ilike(motif), Zone.code_postal.ilike(motif)))
        total = self.db.scalar(select(func.count()).select_from(requete.subquery()))
        requete = requete.order_by(COLONNES_TRI.get(sort, Zone.id))
        requete = requete.offset((page - 1) * size).limit(size)
        zones = list(self.db.scalars(requete).all())
        return zones, total
        
    def chercher_par_id(self, zone_id:int) -> Zone | None:
        return self.db.get(Zone, zone_id)
        
    def chercher_par_code_postal(self, code_postal:str)-> Zone | None:
        requete = select(Zone).where(Zone.code_postal==code_postal)
        return self.db.execute(requete).scalar_one_or_none()
    
    def ajouter(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.commit()
        self.db.refresh(zone)
        return zone
    
    def modifier(self, zone: Zone) -> Zone:
        self.db.commit()
        self.db.refresh(zone)
        return zone
    
    def supprimer(self,zone: Zone) -> None:
        self.db.delete(zone)
        self.db.commit()

    def a_des_colis(self, zone_id: int) -> bool:
        return self.db.scalar(select(Colis.id).where(Colis.id_zone == zone_id).limit(1)) is not None

    def a_des_livreurs(self, zone_id: int) -> bool:
        return self.db.scalar(select(Livreur.id).where(Livreur.id_zone == zone_id).limit(1)) is not None
