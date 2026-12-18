from abc import ABC, abstractmethod

from app.modules.colis.schemas import ColisCreate, ColisRead, HistoriqueRead, ColisChangerStatut


class ColisService(ABC):
    @abstractmethod
    def creer(self, data: ColisCreate) -> ColisRead: ...

    @abstractmethod
    def obtenir(self, colis_id: int) -> ColisRead: ...

    @abstractmethod
    def historique(self, colis_id: int) -> list[HistoriqueRead]: ...
    
    @abstractmethod
    def affecter(self, colis_id: int, id_livreur: int) -> ColisRead: ...
    
    @abstractmethod
    def changer_statut(self, colis_id: int, data: ColisChangerStatut) -> ColisRead: ...
    
    @abstractmethod
    def lister_par_client(self, client_id: int) -> list[ColisRead]: ...
    
    @abstractmethod
    def lister_par_livreur(self, livreur_id: int) -> list[ColisRead]: ...