from abc import ABC, abstractmethod

from app.modules.utilisateurs.models import Utilisateur


class UtilisateurRepository(ABC):
    @abstractmethod
    def ajouter(self, utilisateur: Utilisateur) -> Utilisateur: ...

    @abstractmethod
    def chercher_par_id(self, utilisateur_id: int) -> Utilisateur | None: ...

    @abstractmethod
    def chercher_par_email(self, email: str) -> Utilisateur | None: ...
