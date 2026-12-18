from app.modules.destinataires import mapper
from app.modules.destinataires.exceptions import DestinataireIntrouvable, SuppressionImpossible
from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.repository import DestinataireRepository
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireRead, DestinataireUpdate
from app.modules.destinataires.service import DestinataireService


class DestinataireServiceImpl(DestinataireService):
    def __init__(self, repo: DestinataireRepository):
        self.repo = repo

    def _recuperer(self, destinataire_id: int) -> Destinataire:
        d = self.repo.chercher_par_id(destinataire_id)
        if d is None:
            raise DestinataireIntrouvable(destinataire_id)
        return d

    def obtenir(self, destinataire_id: int) -> DestinataireRead:
        return mapper.to_read(self._recuperer(destinataire_id))

    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[DestinataireRead], int]:
        ds, total = self.repo.lister(q, page, size, sort)
        return mapper.to_read_list(ds), total

    def creer(self, data: DestinataireCreate) -> DestinataireRead:
        return mapper.to_read(self.repo.ajouter(mapper.to_model(data)))

    def modifier(self, destinataire_id: int, data: DestinataireUpdate) -> DestinataireRead:
        d = self._recuperer(destinataire_id)
        mapper.apply_update(d, data)
        return mapper.to_read(self.repo.modifier(d))

    def supprimer(self, destinataire_id: int) -> None:
        d = self._recuperer(destinataire_id)
        if self.repo.a_des_colis(destinataire_id):
            raise SuppressionImpossible("Destinataire lié à des colis")
        self.repo.supprimer(d)