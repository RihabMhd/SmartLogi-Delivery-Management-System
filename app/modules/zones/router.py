from fastapi import APIRouter, Depends, Path, Query, status

from app.modules.auth.dependencies import get_gestionnaire, get_gestionnaire_ou_client
from app.core.pagination import Page, PaginationParams, creer_page
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate
from app.modules.zones.service import ZoneService

router = APIRouter(prefix="/zones", tags=["Zones"])
ID = Path(..., ge=1, le=2_147_483_647)


@router.get("", response_model=Page[ZoneRead], dependencies=[Depends(get_gestionnaire_ou_client)])
def lister_zones(
    q: str | None = Query(None, description="Mot-clé (nom ou code postal)"),
    params: PaginationParams = Depends(),
    service: ZoneService = Depends(get_zone_service),
):
    items, total = service.lister(q, params.page, params.size, params.sort)
    return creer_page(items, total, params)


@router.get("/{zone_id}", response_model=ZoneRead, dependencies=[Depends(get_gestionnaire_ou_client)])
def obtenir_zone(zone_id: int = ID, service: ZoneService = Depends(get_zone_service)):
    return service.obtenir(zone_id)


@router.post("", response_model=ZoneRead, status_code=status.HTTP_201_CREATED, dependencies=[Depends(get_gestionnaire)])
def creer_zone(data: ZoneCreate, service: ZoneService = Depends(get_zone_service)):
    return service.creer(data)


@router.patch("/{zone_id}", response_model=ZoneRead, dependencies=[Depends(get_gestionnaire)])
def modifier_zone(data: ZoneUpdate, zone_id: int = ID, service: ZoneService = Depends(get_zone_service)):
    return service.modifier(zone_id, data)


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(get_gestionnaire)])
def supprimer_zone(zone_id: int = ID, service: ZoneService = Depends(get_zone_service)):
    service.supprimer(zone_id)