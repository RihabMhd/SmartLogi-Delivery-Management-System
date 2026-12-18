from app.modules.zones.service import ZoneService
from app.modules.zones.repository import ZoneRepository
from app.modules.zones import mapper
from app.modules.zones.exceptions import ZoneIntrouvable, CodePostalDejaUtilise, SuppressionImpossible
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneRead

class ZoneServiceImpl(ZoneService):
    def __init__(self, repo: ZoneRepository):
        self.repo = repo
        
    def obtenir(self, zone_id: int) -> ZoneRead:
        zone = self.repo.chercher_par_id(zone_id)
        if zone is None:
            raise ZoneIntrouvable(zone_id)
        return mapper.to_read(zone)
    
    def creer(self, data: ZoneCreate) -> ZoneRead:
        existante = self.repo.chercher_par_code_postal(data.code_postal)
        if existante is not None:
            raise CodePostalDejaUtilise(data.code_postal)
        zone = mapper.to_model(data)
        zone = self.repo.ajouter(zone)
        return mapper.to_read(zone)
    
    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[ZoneRead], int]:
        zones, total = self.repo.lister(q, page, size, sort)
        return mapper.to_read_list(zones), total
    
    def supprimer(self, zone_id: int) -> None:
        zone = self.repo.chercher_par_id(zone_id)
        if zone is None:
            raise ZoneIntrouvable(zone_id)
        if self.repo.a_des_colis(zone_id) or self.repo.a_des_livreurs(zone_id):
            raise SuppressionImpossible("Zone liée à des colis ou à des livreurs")
        self.repo.supprimer(zone)
        
    def modifier(self, zone_id: int, data: ZoneUpdate) -> ZoneRead:
        zone = self.repo.chercher_par_id(zone_id)
        if zone is None:
            raise ZoneIntrouvable(zone_id)
        if data.code_postal is not None:
            autre = self.repo.chercher_par_code_postal(data.code_postal)
            if autre is not None and autre.id != zone_id:
                raise CodePostalDejaUtilise(data.code_postal)
        mapper.apply_update(zone, data)
        zone = self.repo.modifier(zone)
        return mapper.to_read(zone)
        
            