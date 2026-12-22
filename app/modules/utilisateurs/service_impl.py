import logging

from app.modules.clients.service import ClientService
from app.modules.livreurs.service import LivreurService
from app.modules.utilisateurs import mapper
from app.modules.utilisateurs.exceptions import (
    EmailCompteDejaUtilise,
    FicheDejaLiee,
    SuppressionCompteImpossible,
    UtilisateurIntrouvable,
)
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.schemas import UtilisateurCreate, UtilisateurResponse
from app.modules.utilisateurs.service import UtilisateurService

logger = logging.getLogger(__name__)


class UtilisateurServiceImpl(UtilisateurService):
    def __init__(self, repo: UtilisateurRepository, livreur_service: LivreurService, client_service: ClientService):
        self.repo = repo
        self.livreur_service = livreur_service
        self.client_service = client_service

    def _recuperer(self, utilisateur_id: int) -> Utilisateur:
        utilisateur = self.repo.chercher_par_id(utilisateur_id)
        if utilisateur is None:
            raise UtilisateurIntrouvable(utilisateur_id)
        return utilisateur

    def creer(self, data: UtilisateurCreate) -> UtilisateurResponse:
        email = str(data.email).strip().lower()
        if self.repo.chercher_par_email(email) is not None:
            raise EmailCompteDejaUtilise(email)
        if data.id_livreur is not None:
            self.livreur_service.obtenir(data.id_livreur)  # 404 si la fiche n'existe pas
            if self.repo.chercher_par_livreur(data.id_livreur) is not None:
                raise FicheDejaLiee()
        if data.id_client_expediteur is not None:
            self.client_service.obtenir(data.id_client_expediteur)  # 404
            if self.repo.chercher_par_client(data.id_client_expediteur) is not None:
                raise FicheDejaLiee()
        utilisateur = self.repo.ajouter(mapper.to_model(data))
        logger.info("Compte créé id=%s role=%s", utilisateur.id, utilisateur.role.value)
        return mapper.to_response(utilisateur)

    def obtenir(self, utilisateur_id: int) -> UtilisateurResponse:
        return mapper.to_response(self._recuperer(utilisateur_id))

    def lister(self, role: RoleUtilisateur | None, page: int, size: int, sort: str):
        utilisateurs, total = self.repo.lister(role, page, size, sort)
        return mapper.to_response_list(utilisateurs), total

    def supprimer(self, utilisateur_id: int, courant: Utilisateur) -> None:
        utilisateur = self._recuperer(utilisateur_id)
        if utilisateur.id == courant.id:
            raise SuppressionCompteImpossible("Vous ne pouvez pas supprimer votre propre compte")
        # Un livreur qui a encore des colis non livrés : plus personne ne pourrait les faire avancer
        if utilisateur.id_livreur is not None and self.livreur_service.a_colis_non_livres(utilisateur.id_livreur):
            raise SuppressionCompteImpossible("Ce livreur a encore des colis non livrés")
        self.repo.supprimer(utilisateur)  # la fiche livreur/client n'est pas supprimée
        logger.info("Compte supprimé id=%s", utilisateur_id)
