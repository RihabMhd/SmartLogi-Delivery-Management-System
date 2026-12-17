from app.modules.livreurs import mapper
from app.modules.livreurs.exceptions import LivreurIntrouvable
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate, LivreurRead, LivreurUpdate
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService


class LivreurServiceImpl(LivreurService):
    def __init__(self, repo: LivreurRepository, zone_service: ZoneService):
        self.repo = repo
        self.zone_service = zone_service

    def _recuperer(self, livreur_id: int) -> Livreur:
        livreur = self.repo.chercher_par_id(livreur_id)
        if livreur is None:
            raise LivreurIntrouvable(livreur_id)
        return livreur

    def obtenir(self, livreur_id: int) -> LivreurRead:
        return mapper.to_read(self._recuperer(livreur_id))

    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[LivreurRead], int]:
        livreurs, total = self.repo.lister(q, page, size, sort)
        return mapper.to_read_list(livreurs), total

    def creer(self, data: LivreurCreate) -> LivreurRead:
        self.zone_service.obtenir(data.id_zone)  # 404 si la zone n'existe pas
        livreur = self.repo.ajouter(mapper.to_model(data))
        return mapper.to_read(livreur)

    def modifier(self, livreur_id: int, data: LivreurUpdate) -> LivreurRead:
        livreur = self._recuperer(livreur_id)
        if data.id_zone is not None:
            self.zone_service.obtenir(data.id_zone)
        mapper.apply_update(livreur, data)
        return mapper.to_read(self.repo.modifier(livreur))

    def supprimer(self, livreur_id: int) -> None:
        self.repo.supprimer(self._recuperer(livreur_id))