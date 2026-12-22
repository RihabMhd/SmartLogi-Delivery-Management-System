from abc import ABC, abstractmethod

from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur


class UtilisateurRepository(ABC):
    @abstractmethod
    def ajouter(self, utilisateur: Utilisateur) -> Utilisateur: ...

    @abstractmethod
    def chercher_par_id(self, utilisateur_id: int) -> Utilisateur | None: ...

    @abstractmethod
    def chercher_par_email(self, email: str) -> Utilisateur | None: ...

    @abstractmethod
    def chercher_par_livreur(self, livreur_id: int) -> Utilisateur | None: ...

    @abstractmethod
    def chercher_par_client(self, client_id: int) -> Utilisateur | None: ...

    @abstractmethod
    def lister(
        self, role: RoleUtilisateur | None = None, page: int = 1, size: int = 10, sort: str = "id"
    ) -> tuple[list[Utilisateur], int]: ...

    @abstractmethod
    def supprimer(self, utilisateur: Utilisateur) -> None: ...
