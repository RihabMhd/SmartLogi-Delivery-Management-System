from abc import ABC, abstractmethod
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate

class ZoneService(ABC):
    
    @abstractmethod
    def obtenir(self, zone_id: int) -> ZoneRead:
        pass
    
    @abstractmethod
    def lister(self, q: str|None=None, page: int=1, size:int=10, sort:str="id") -> tuple[list[ZoneRead], int]:
        pass
    
    @abstractmethod
    def creer(self, data: ZoneCreate) -> ZoneRead:
        pass
    
    @abstractmethod
    def modifier(self, zone_id: int, data: ZoneUpdate) -> ZoneRead:
        pass
    
    @abstractmethod
    def supprimer(self, zone_id: int) -> None:
        pass
    