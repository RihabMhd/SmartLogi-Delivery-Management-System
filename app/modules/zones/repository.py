from abc import ABC, abstractmethod
from app.modules.zones.models import Zone

class ZoneRepository(ABC):
    
    @abstractmethod
    def chercher_par_id(self, zone_id:int) -> Zone | None:
        pass
    
    @abstractmethod
    def chercher_par_code_postal(self, code_postal:str) -> Zone | None:
        pass
    
    @abstractmethod
    def lister(self, q: str | None = None, page: int = 1 , size: int = 10 , sort: str = "id") -> tuple[list[Zone], int]:
        pass
    
    @abstractmethod
    def ajouter(self, zone: Zone) -> Zone:
        pass
    
    @abstractmethod
    def modifier(self, zone: Zone) -> Zone:
        pass
    
    @abstractmethod
    def supprimer(self, zone: Zone) -> None:
        pass


    @abstractmethod
    def a_des_colis(self, zone_id: int) -> bool: ...

    @abstractmethod
    def a_des_livreurs(self, zone_id: int) -> bool: ...