from fastapi import APIRouter, Depends, Path, status

from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.schemas import ColisAffecter, ColisCreate, ColisRead, HistoriqueRead
from app.modules.colis.service import ColisService

router = APIRouter(prefix="/colis", tags=["Colis"])
ID = Path(..., ge=1, le=2_147_483_647)


@router.post("", response_model=ColisRead, status_code=status.HTTP_201_CREATED)
def creer_colis(data: ColisCreate, service: ColisService = Depends(get_colis_service)):
    return service.creer(data)


@router.get("/{colis_id}", response_model=ColisRead)
def obtenir_colis(colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.obtenir(colis_id)


@router.get("/{colis_id}/historique", response_model=list[HistoriqueRead])
def historique_colis(colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.historique(colis_id)

@router.patch("/{colis_id}/affecter", response_model=ColisRead)
def affecter_colis(data: ColisAffecter, colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.affecter(colis_id, data.id_livreur)