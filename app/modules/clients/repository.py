from abc import ABC, abstractmethod

from app.modules.clients.models import ClientExpediteur


class ClientRepository(ABC):
    @abstractmethod
    def chercher_par_id(self, client_id: int) -> ClientExpediteur | None: ...

    @abstractmethod
    def chercher_par_email(self, email: str) -> ClientExpediteur | None: ...

    @abstractmethod
    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[ClientExpediteur], int]: ...

    @abstractmethod
    def ajouter(self, client: ClientExpediteur) -> ClientExpediteur: ...

    @abstractmethod
    def modifier(self, client: ClientExpediteur) -> ClientExpediteur: ...

    @abstractmethod
    def supprimer(self, client: ClientExpediteur) -> None: ...


    @abstractmethod
    def a_des_colis(self, client_id: int) -> bool: ...