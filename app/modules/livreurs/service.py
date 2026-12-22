from abc import ABC, abstractmethod

from app.modules.livreurs.schemas import LivreurCreate, LivreurRead, LivreurUpdate


class LivreurService(ABC):
    @abstractmethod
    def obtenir(self, livreur_id: int) -> LivreurRead: ...

    @abstractmethod
    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[LivreurRead], int]: ...

    @abstractmethod
    def creer(self, data: LivreurCreate) -> LivreurRead: ...

    @abstractmethod
    def modifier(self, livreur_id: int, data: LivreurUpdate) -> LivreurRead: ...

    @abstractmethod
    def supprimer(self, livreur_id: int) -> None: ...

    @abstractmethod
    def a_colis_non_livres(self, livreur_id: int) -> bool: ...