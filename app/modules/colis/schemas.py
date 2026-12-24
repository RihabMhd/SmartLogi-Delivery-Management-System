from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.colis.enums import PrioriteColis, StatutColis


class ColisCreate(BaseModel):
    description: str | None = None
    poids: float = Field(..., gt=0)
    priorite: PrioriteColis = PrioriteColis.NORMALE
    ville_destination: str = Field(..., min_length=1, max_length=100)
    id_client_expediteur: int = Field(..., ge=1)
    id_destinataire: int = Field(..., ge=1)
    id_zone: int = Field(..., ge=1)


class ColisRead(BaseModel):
    id: int
    numero_suivi: str
    description: str | None
    poids: float
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    date_creation: datetime
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int
    id_livreur: int | None
    chemin_preuve_livraison: str | None = None
    model_config = ConfigDict(from_attributes=True)


class HistoriqueRead(BaseModel):
    id: int
    id_colis: int
    statut: StatutColis
    date_changement: datetime
    commentaire: str | None
    model_config = ConfigDict(from_attributes=True)
    
class ColisAffecter(BaseModel):
    id_livreur: int = Field(..., ge=1, le=2_147_483_647)
    
class ColisChangerStatut(BaseModel):
    id_livreur: int = Field(..., ge=1, le=2_147_483_647)
    statut: StatutColis
    commentaire: str | None = None


class ColisUpdate(BaseModel):
    description: str | None = None
    poids: float | None = Field(default=None, gt=0)
    priorite: PrioriteColis | None = None
    ville_destination: str | None = Field(default=None, min_length=1, max_length=100)
    id_zone: int | None = Field(default=None, ge=1, le=2_147_483_647)


class EtapeSuivi(BaseModel):
    statut: StatutColis
    date_changement: datetime
    model_config = ConfigDict(from_attributes=True)


class SuiviRead(BaseModel):
    numero_suivi: str
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    date_creation: datetime
    etapes: list[EtapeSuivi]

class ColisCreateClient(BaseModel):
    description: str | None = None
    poids: float = Field(..., gt=0)
    priorite: PrioriteColis = PrioriteColis.NORMALE
    ville_destination: str = Field(..., min_length=1, max_length=100)
    id_destinataire: int = Field(..., ge=1)
    id_zone: int = Field(..., ge=1)
    
class ColisChangerStatutLivreur(BaseModel):
    statut: StatutColis
    commentaire: str | None = None
    