from fastapi import APIRouter, Depends, Path, Query, status

from app.core.pagination import Page, PaginationParams, creer_page
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.schemas import LivreurCreate, LivreurRead, LivreurUpdate
from app.modules.livreurs.service import LivreurService

router = APIRouter(prefix="/livreurs", tags=["Livreurs"])
ID = Path(..., ge=1, le=2_147_483_647)


@router.get("", response_model=Page[LivreurRead])
def lister_livreurs(
    q: str | None = Query(None, description="Mot-clé (nom, prénom, téléphone, véhicule)"),
    params: PaginationParams = Depends(),
    service: LivreurService = Depends(get_livreur_service),
):
    items, total = service.lister(q, params.page, params.size, params.sort)
    return creer_page(items, total, params)


@router.get("/{livreur_id}", response_model=LivreurRead)
def obtenir_livreur(livreur_id: int = ID, service: LivreurService = Depends(get_livreur_service)):
    return service.obtenir(livreur_id)


@router.post("", response_model=LivreurRead, status_code=status.HTTP_201_CREATED)
def creer_livreur(data: LivreurCreate, service: LivreurService = Depends(get_livreur_service)):
    return service.creer(data)


@router.patch("/{livreur_id}", response_model=LivreurRead)
def modifier_livreur(data: LivreurUpdate, livreur_id: int = ID, service: LivreurService = Depends(get_livreur_service)):
    return service.modifier(livreur_id, data)


@router.delete("/{livreur_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_livreur(livreur_id: int = ID, service: LivreurService = Depends(get_livreur_service)):
    service.supprimer(livreur_id)