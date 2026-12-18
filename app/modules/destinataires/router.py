from fastapi import APIRouter, Depends, Path, Query, status

from app.core.pagination import Page, PaginationParams, creer_page
from app.modules.destinataires.dependencies import get_destinataire_service
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireRead, DestinataireUpdate
from app.modules.destinataires.service import DestinataireService

router = APIRouter(prefix="/destinataires", tags=["Destinataires"])
ID = Path(..., ge=1, le=2_147_483_647)


@router.get("", response_model=Page[DestinataireRead])
def lister_destinataires(
    q: str | None = Query(None, description="Mot-clé (nom, prénom, email, téléphone)"),
    params: PaginationParams = Depends(),
    service: DestinataireService = Depends(get_destinataire_service),
):
    items, total = service.lister(q, params.page, params.size, params.sort)
    return creer_page(items, total, params)


@router.get("/{destinataire_id}", response_model=DestinataireRead)
def obtenir_destinataire(destinataire_id: int = ID, service: DestinataireService = Depends(get_destinataire_service)):
    return service.obtenir(destinataire_id)


@router.post("", response_model=DestinataireRead, status_code=status.HTTP_201_CREATED)
def creer_destinataire(data: DestinataireCreate, service: DestinataireService = Depends(get_destinataire_service)):
    return service.creer(data)


@router.patch("/{destinataire_id}", response_model=DestinataireRead)
def modifier_destinataire(data: DestinataireUpdate, destinataire_id: int = ID, service: DestinataireService = Depends(get_destinataire_service)):
    return service.modifier(destinataire_id, data)


@router.delete("/{destinataire_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_destinataire(destinataire_id: int = ID, service: DestinataireService = Depends(get_destinataire_service)):
    service.supprimer(destinataire_id)