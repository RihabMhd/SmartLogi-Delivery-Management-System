from abc import ABC, abstractmethod

from app.modules.colis.schemas import ColisCreate, ColisRead, HistoriqueRead


class ColisService(ABC):
    @abstractmethod
    def creer(self, data: ColisCreate) -> ColisRead: ...

    @abstractmethod
    def obtenir(self, colis_id: int) -> ColisRead: ...

    @abstractmethod
    def historique(self, colis_id: int) -> list[HistoriqueRead]: ...
    
    @abstractmethod
    def affecter(self, colis_id: int, id_livreur: int) -> ColisRead: ...