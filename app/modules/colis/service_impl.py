import uuid
from datetime import datetime

from app.modules.clients.service import ClientService
from app.modules.colis import mapper
from app.modules.colis.enums import StatutColis
from app.modules.colis.exceptions import (
    AffectationImpossible,
    ColisIntrouvable,
    LivreurNonAssigne,
    TransitionInvalide,
)
from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisChangerStatut, ColisCreate, ColisRead, HistoriqueRead
from app.modules.colis.service import ColisService
from app.modules.colis.transitions import TRANSITIONS
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService

STATUTS_AFFECTABLES = {StatutColis.CREE, StatutColis.COLLECTE, StatutColis.ENSTOCK}

class ColisServiceImpl(ColisService):
    def __init__(
        self,
        repo: ColisRepository,
        client_service: ClientService,
        destinataire_service: DestinataireService,
        zone_service: ZoneService,
    ):
        self.repo = repo
        self.client_service = client_service
        self.destinataire_service = destinataire_service
        self.zone_service = zone_service

    def _recuperer(self, colis_id: int) -> Colis:
        colis = self.repo.chercher_par_id(colis_id)
        if colis is None:
            raise ColisIntrouvable(colis_id)
        return colis

    def _ajouter_historique(self, colis: Colis, statut: StatutColis, commentaire: str | None = None) -> None:
        # n'écrit qu'une ligne : le commit est fait par l'opération appelante
        self.repo.ajouter_historique(
            HistoriqueLivraison(id_colis=colis.id, statut=statut, commentaire=commentaire)
        )

    @staticmethod
    def _generer_numero_suivi() -> str:
        return f"SL-{datetime.now():%Y%m%d}-{uuid.uuid4().hex[:8].upper()}"

    def creer(self, data: ColisCreate) -> ColisRead:
        # les 3 vérifications lèvent un 404 si l'élément n'existe pas
        self.client_service.obtenir(data.id_client_expediteur)
        self.destinataire_service.obtenir(data.id_destinataire)
        self.zone_service.obtenir(data.id_zone)
        try:
            colis = self.repo.ajouter(mapper.to_model(data, self._generer_numero_suivi()))
            self._ajouter_historique(colis, StatutColis.CREE, "Colis créé")
            self.repo.commit()  # un seul commit pour tout
        except Exception:
            self.repo.rollback()
            raise
        return mapper.to_read(colis)

    def obtenir(self, colis_id: int) -> ColisRead:
        return mapper.to_read(self._recuperer(colis_id))

    def historique(self, colis_id: int) -> list[HistoriqueRead]:
        self._recuperer(colis_id)
        return mapper.historique_to_read_list(self.repo.lister_historique(colis_id))
    
    def affecter(self, colis_id: int, id_livreur: int) -> ColisRead:
        colis = self._recuperer(colis_id)
        livreur = self.livreur_service.obtenir(id_livreur)  # 404 si absent
        if colis.statut not in STATUTS_AFFECTABLES:
            raise AffectationImpossible(f"Statut {colis.statut.value} : affectation impossible")
        if livreur.id_zone != colis.id_zone:
            raise AffectationImpossible("Le livreur n'est pas dans la zone du colis")
        try:
            colis.id_livreur = id_livreur
            self._ajouter_historique(colis, colis.statut, f"Affecté au livreur {id_livreur}")
            self.repo.commit()
        except Exception:
            self.repo.rollback()
            raise
        return mapper.to_read(colis)
    
    def changer_statut(self, colis_id: int, data: ColisChangerStatut) -> ColisRead:
        colis = self._recuperer(colis_id)
        if colis.id_livreur is None or colis.id_livreur != data.id_livreur:
            raise LivreurNonAssigne()
        if TRANSITIONS.get(colis.statut) != data.statut:
            raise TransitionInvalide(colis.statut, data.statut)
        try:
            colis.statut = data.statut
            self._ajouter_historique(colis, data.statut, data.commentaire)
            self.repo.commit()
        except Exception:
            self.repo.rollback()
            raise
        return mapper.to_read(colis)

    def lister_par_client(self, client_id: int) -> list[ColisRead]:
        self.client_service.obtenir(client_id)  # 404 si inconnu (fix C)
        return mapper.to_read_list(self.repo.lister_par_client(client_id))

    def lister_par_livreur(self, livreur_id: int) -> list[ColisRead]:
        self.livreur_service.obtenir(livreur_id)  # 404 si inconnu (fix C)
        return mapper.to_read_list(self.repo.lister_par_livreur(livreur_id))