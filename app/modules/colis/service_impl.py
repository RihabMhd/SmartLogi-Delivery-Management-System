import logging
import uuid
from datetime import datetime
from pathlib import Path

from app.modules.clients.service import ClientService
from app.modules.colis import mapper
from app.modules.colis.enums import StatutColis
from app.modules.colis.exceptions import (
    AffectationImpossible,
    ColisIntrouvable,
    FichierInvalide,
    LivreurNonAssigne,
    ModificationInterdite,
    PreuveManquante,
    StatutIncorrect,
    SuppressionImpossible,
    TransitionInvalide,
)
from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisChangerStatut,
    ColisCreate,
    ColisRead,
    ColisUpdate,
    EtapeSuivi,
    HistoriqueRead,
    SuiviRead,
)
from app.modules.colis.service import ColisService
from app.modules.colis.transitions import TRANSITIONS
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.service import LivreurService
from app.modules.zones.service import ZoneService

logger = logging.getLogger(__name__)

TYPES_AUTORISES = {"image/jpeg": ".jpg", "image/png": ".png", "application/pdf": ".pdf"}
TAILLE_MAX = 5 * 1024 * 1024
DOSSIER_PREUVES = Path("uploads/preuves")

STATUTS_AFFECTABLES = {StatutColis.CREE, StatutColis.COLLECTE, StatutColis.ENSTOCK}

class ColisServiceImpl(ColisService):
    def __init__(
        self,
        repo: ColisRepository,
        client_service: ClientService,
        destinataire_service: DestinataireService,
        zone_service: ZoneService,
        livreur_service: LivreurService,
    ):
        self.repo = repo
        self.client_service = client_service
        self.destinataire_service = destinataire_service
        self.zone_service = zone_service
        self.livreur_service = livreur_service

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
        logger.info("Colis créé id=%s suivi=%s client=%s", colis.id, colis.numero_suivi, data.id_client_expediteur)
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
        logger.info("Colis %s affecté au livreur %s", colis.id, id_livreur)
        return mapper.to_read(colis)
    
    def changer_statut(self, colis_id: int, data: ColisChangerStatut) -> ColisRead:
        colis = self._recuperer(colis_id)
        if colis.id_livreur is None or colis.id_livreur != data.id_livreur:
            raise LivreurNonAssigne()
        if TRANSITIONS.get(colis.statut) != data.statut:
            raise TransitionInvalide(colis.statut, data.statut)
        if data.statut == StatutColis.LIVRE and not colis.chemin_preuve_livraison:
            raise PreuveManquante()
        try:
            colis.statut = data.statut
            self._ajouter_historique(colis, data.statut, data.commentaire)
            self.repo.commit()
        except Exception:
            self.repo.rollback()
            raise
        logger.info("Colis %s : statut -> %s (livreur %s)", colis.id, data.statut.value, data.id_livreur)
        return mapper.to_read(colis)

    def lister_par_client(self, client_id: int) -> list[ColisRead]:
        self.client_service.obtenir(client_id)  # 404 si inconnu (fix C)
        return mapper.to_read_list(self.repo.lister_par_client(client_id))

    def lister_par_livreur(self, livreur_id: int) -> list[ColisRead]:
        self.livreur_service.obtenir(livreur_id)  # 404 si inconnu (fix C)
        return mapper.to_read_list(self.repo.lister_par_livreur(livreur_id))

    def ajouter_preuve(self, colis_id: int, id_livreur: int, type_mime: str | None, contenu: bytes) -> ColisRead:
        colis = self._recuperer(colis_id)
        if colis.id_livreur is None or colis.id_livreur != id_livreur:
            raise LivreurNonAssigne()
        if colis.statut != StatutColis.ENTRANSIT:
            raise StatutIncorrect("La preuve n'est acceptée qu'au statut ENTRANSIT")
        if type_mime not in TYPES_AUTORISES:
            raise FichierInvalide("Type autorisé : JPEG, PNG ou PDF")
        if len(contenu) > TAILLE_MAX:
            raise FichierInvalide("Fichier trop volumineux (5 Mo maximum)")
        DOSSIER_PREUVES.mkdir(parents=True, exist_ok=True)
        chemin = DOSSIER_PREUVES / f"{uuid.uuid4().hex}{TYPES_AUTORISES[type_mime]}"
        chemin.write_bytes(contenu)
        try:
            colis.chemin_preuve_livraison = str(chemin)
            self._ajouter_historique(colis, colis.statut, "Preuve de livraison ajoutée")
            self.repo.commit()
        except Exception:
            self.repo.rollback()
            chemin.unlink(missing_ok=True)
            raise
        logger.info("Preuve ajoutée colis=%s livreur=%s", colis.id, id_livreur)
        return mapper.to_read(colis)

    def modifier(self, colis_id: int, data: ColisUpdate) -> ColisRead:
        colis = self._recuperer(colis_id)
        changements = data.model_dump(exclude_none=True)
        if colis.statut != StatutColis.CREE and set(changements) - {"priorite"}:
            raise ModificationInterdite("Seule la priorité est modifiable hors statut CREE")
        zone_changee = "id_zone" in changements and changements["id_zone"] != colis.id_zone
        if zone_changee:
            self.zone_service.obtenir(changements["id_zone"])  # 404 si absente
        try:
            affectation_annulee = zone_changee and colis.id_livreur is not None
            mapper.apply_update(colis, data)
            if affectation_annulee:
                colis.id_livreur = None
                self._ajouter_historique(colis, colis.statut, "Affectation annulée : changement de zone")
            self.repo.commit()
        except Exception:
            self.repo.rollback()
            raise
        logger.info("Colis %s modifié", colis.id)
        return mapper.to_read(colis)

    def supprimer(self, colis_id: int) -> None:
        colis = self._recuperer(colis_id)
        if colis.statut != StatutColis.CREE:
            raise SuppressionImpossible("Un colis ne peut être supprimé qu'au statut CREE")
        try:
            self.repo.supprimer(colis)
            self.repo.commit()
        except Exception:
            self.repo.rollback()
            raise
        logger.info("Colis %s supprimé", colis_id)

    def lister(self, statut, id_zone, ville, priorite, id_livreur, q, page, size, sort):
        items, total = self.repo.lister(statut, id_zone, ville, priorite, id_livreur, q, page, size, sort)
        return mapper.to_read_list(items), total

    def suivre(self, numero_suivi: str) -> SuiviRead:
        colis = self.repo.chercher_par_numero(numero_suivi)
        if colis is None:
            raise ColisIntrouvable(numero_suivi)
        etapes = [EtapeSuivi.model_validate(l) for l in self.repo.lister_historique(colis.id)]
        return SuiviRead(
            numero_suivi=colis.numero_suivi,
            statut=colis.statut,
            priorite=colis.priorite,
            ville_destination=colis.ville_destination,
            date_creation=colis.date_creation,
            etapes=etapes,
        )
