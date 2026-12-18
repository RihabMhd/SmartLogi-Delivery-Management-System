from abc import ABC, abstractmethod

from app.modules.destinataires.models import Destinataire


class DestinataireRepository(ABC):
    @abstractmethod
    def chercher_par_id(self, destinataire_id: int) -> Destinataire | None: ...

    @abstractmethod
    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[Destinataire], int]: ...

    @abstractmethod
    def ajouter(self, destinataire: Destinataire) -> Destinataire: ...

    @abstractmethod
    def modifier(self, destinataire: Destinataire) -> Destinataire: ...

    @abstractmethod
    def supprimer(self, destinataire: Destinataire) -> None: ...


    @abstractmethod
    def a_des_colis(self, destinataire_id: int) -> bool: ...