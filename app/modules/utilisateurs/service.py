from abc import ABC, abstractmethod

from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.schemas import UtilisateurCreate, UtilisateurResponse


class UtilisateurService(ABC):
    @abstractmethod
    def creer(self, data: UtilisateurCreate) -> UtilisateurResponse: ...

    @abstractmethod
    def obtenir(self, utilisateur_id: int) -> UtilisateurResponse: ...

    @abstractmethod
    def lister(
        self, role: RoleUtilisateur | None, page: int, size: int, sort: str
    ) -> tuple[list[UtilisateurResponse], int]: ...

    @abstractmethod
    def supprimer(self, utilisateur_id: int, courant: Utilisateur) -> None: ...
