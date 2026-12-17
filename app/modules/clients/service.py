from abc import ABC, abstractmethod

from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate


class ClientService(ABC):
    @abstractmethod
    def obtenir(self, client_id: int) -> ClientRead: ...

    @abstractmethod
    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[ClientRead], int]: ...

    @abstractmethod
    def creer(self, data: ClientCreate) -> ClientRead: ...

    @abstractmethod
    def modifier(self, client_id: int, data: ClientUpdate) -> ClientRead: ...

    @abstractmethod
    def supprimer(self, client_id: int) -> None: ...