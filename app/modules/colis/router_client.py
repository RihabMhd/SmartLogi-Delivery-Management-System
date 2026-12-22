from fastapi import APIRouter, Depends, Path, status

from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.schemas import ColisCreate, ColisCreateClient, ColisRead
from app.modules.colis.service import ColisService

router = APIRouter(prefix="/clients/{client_id}/colis", tags=["Colis (client)"])
ID = Path(..., ge=1, le=2_147_483_647)


@router.post("", response_model=ColisRead, status_code=status.HTTP_201_CREATED)
def creer_colis(data: ColisCreateClient, client_id: int = ID, service: ColisService = Depends(get_colis_service)):
    colis = ColisCreate(**data.model_dump(), id_client_expediteur=client_id)
    return service.creer(colis)


@router.get("", response_model=list[ColisRead])
def lister_mes_colis(client_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.lister_par_client(client_id)