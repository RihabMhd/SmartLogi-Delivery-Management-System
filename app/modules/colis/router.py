from fastapi import APIRouter, Depends, File, Form, Path, Query, Response, UploadFile, status

from app.core.pagination import Page, PaginationParams, creer_page
from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.enums import PrioriteColis, StatutColis
from app.modules.colis.schemas import (
    ColisAffecter,
    ColisChangerStatut,
    ColisCreate,
    ColisRead,
    ColisUpdate,
    HistoriqueRead,
)
from app.modules.colis.service import ColisService
from app.modules.colis.service_impl import TAILLE_MAX

router = APIRouter(prefix="/colis", tags=["Colis"])
ID = Path(..., ge=1, le=2_147_483_647)


@router.post("", response_model=ColisRead, status_code=status.HTTP_201_CREATED)
def creer_colis(data: ColisCreate, service: ColisService = Depends(get_colis_service)):
    return service.creer(data)


@router.get("", response_model=Page[ColisRead])
def lister_colis(
    statut: StatutColis | None = Query(None),
    id_zone: int | None = Query(None, ge=1),
    ville: str | None = Query(None),
    priorite: PrioriteColis | None = Query(None),
    id_livreur: int | None = Query(None, ge=1),
    q: str | None = Query(None, description="Numéro de suivi, description, ville"),
    params: PaginationParams = Depends(),
    service: ColisService = Depends(get_colis_service),
):
    items, total = service.lister(statut, id_zone, ville, priorite, id_livreur, q, params.page, params.size, params.sort)
    return creer_page(items, total, params)


@router.get("/client/{client_id}", response_model=list[ColisRead])
def colis_du_client(client_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.lister_par_client(client_id)


@router.get("/livreur/{livreur_id}", response_model=list[ColisRead])
def colis_du_livreur(livreur_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.lister_par_livreur(livreur_id)


@router.get("/{colis_id}", response_model=ColisRead)
def obtenir_colis(colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.obtenir(colis_id)


@router.get("/{colis_id}/historique", response_model=list[HistoriqueRead])
def historique_colis(colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.historique(colis_id)


@router.patch("/{colis_id}/affecter", response_model=ColisRead)
def affecter_colis(data: ColisAffecter, colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.affecter(colis_id, data.id_livreur)


@router.patch("/{colis_id}/statut", response_model=ColisRead)
def changer_statut(data: ColisChangerStatut, colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.changer_statut(colis_id, data)


@router.post("/{colis_id}/preuve", response_model=ColisRead)
def ajouter_preuve(
    colis_id: int = ID,
    id_livreur: int = Form(..., ge=1, le=2_147_483_647),
    fichier: UploadFile = File(...),
    service: ColisService = Depends(get_colis_service),
):
    contenu = fichier.file.read(TAILLE_MAX + 1)  # 1 octet de trop pour détecter > 5 Mo
    return service.ajouter_preuve(colis_id, id_livreur, fichier.content_type, contenu)


@router.patch("/{colis_id}", response_model=ColisRead)
def modifier_colis(data: ColisUpdate, colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.modifier(colis_id, data)


@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_colis(colis_id: int = ID, service: ColisService = Depends(get_colis_service)):
    service.supprimer(colis_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
