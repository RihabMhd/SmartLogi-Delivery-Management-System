from abc import ABC, abstractmethod

from app.modules.colis.models import Colis, HistoriqueLivraison


class ColisRepository(ABC):
    @abstractmethod
    def chercher_par_id(self, colis_id: int) -> Colis | None: ...

    @abstractmethod
    def ajouter(self, colis: Colis) -> Colis: ...  

    @abstractmethod
    def ajouter_historique(self, ligne: HistoriqueLivraison) -> None: ... 

    @abstractmethod
    def lister_historique(self, colis_id: int) -> list[HistoriqueLivraison]: ...

    @abstractmethod
    def commit(self) -> None: ...

    @abstractmethod
    def rollback(self) -> None: ...
    
    @abstractmethod
    def lister_par_client(self, client_id: int) -> list[Colis]: ...
    
    @abstractmethod
    def lister_par_livreur(self, livreur_id: int) -> list[Colis]: ...