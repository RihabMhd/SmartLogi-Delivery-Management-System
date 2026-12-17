from abc import ABC, abstractmethod

from app.modules.destinataires.schemas import DestinataireCreate, DestinataireRead, DestinataireUpdate


class DestinataireService(ABC):
    @abstractmethod
    def obtenir(self, destinataire_id: int) -> DestinataireRead: ...

    @abstractmethod
    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[DestinataireRead], int]: ...

    @abstractmethod
    def creer(self, data: DestinataireCreate) -> DestinataireRead: ...

    @abstractmethod
    def modifier(self, destinataire_id: int, data: DestinataireUpdate) -> DestinataireRead: ...

    @abstractmethod
    def supprimer(self, destinataire_id: int) -> None: ...