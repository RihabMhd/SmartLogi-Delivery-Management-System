from fastapi import APIRouter, Depends, Query, status

from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate
from app.modules.zones.service import ZoneService
from app.core.pagination import Page, PaginationParams, creer_page

router = APIRouter(prefix="/zones", tags=["Zones"])


@router.get("", response_model=Page[ZoneRead])
def lister_zones(
    q: str | None = Query(None, description="Mot-clé (nom ou code postal)"),
    params: PaginationParams = Depends(),
    service: ZoneService = Depends(get_zone_service),
):
    items, total = service.lister(q, params.page, params.size, params.sort)
    return creer_page(items, total, params)


@router.get("/{zone_id}", response_model=ZoneRead)
def obtenir_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    return service.obtenir(zone_id)


@router.post("", response_model=ZoneRead, status_code=status.HTTP_201_CREATED)
def creer_zone(data: ZoneCreate, service: ZoneService = Depends(get_zone_service)):
    return service.creer(data)


@router.patch("/{zone_id}", response_model=ZoneRead)
def modifier_zone(zone_id: int, data: ZoneUpdate, service: ZoneService = Depends(get_zone_service)):
    return service.modifier(zone_id, data)


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    service.supprimer(zone_id)