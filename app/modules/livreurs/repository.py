from abc import ABC, abstractmethod

from app.modules.livreurs.models import Livreur


class LivreurRepository(ABC):
    @abstractmethod
    def chercher_par_id(self, livreur_id: int) -> Livreur | None: ...

    @abstractmethod
    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[Livreur], int]: ...

    @abstractmethod
    def ajouter(self, livreur: Livreur) -> Livreur: ...

    @abstractmethod
    def modifier(self, livreur: Livreur) -> Livreur: ...

    @abstractmethod
    def supprimer(self, livreur: Livreur) -> None: ...


    @abstractmethod
    def a_des_colis(self, livreur_id: int) -> bool: ...

    @abstractmethod
    def a_colis_non_livres(self, livreur_id: int) -> bool: ...