from abc import ABC, abstractmethod

from app.modules.colis.schemas import ColisCreate, ColisRead, HistoriqueRead, ColisChangerStatut, ColisUpdate, SuiviRead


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


    @abstractmethod
    def ajouter_preuve(self, colis_id: int, id_livreur: int, type_mime: str | None, contenu: bytes) -> ColisRead: ...

    @abstractmethod
    def modifier(self, colis_id: int, data: ColisUpdate) -> ColisRead: ...

    @abstractmethod
    def supprimer(self, colis_id: int) -> None: ...

    @abstractmethod
    def lister(self, statut, id_zone, ville, priorite, id_livreur, q, page, size, sort) -> tuple[list[ColisRead], int]: ...

    @abstractmethod
    def suivre(self, numero_suivi: str) -> SuiviRead: ...