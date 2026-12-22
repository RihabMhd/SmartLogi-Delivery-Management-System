from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.core.pagination import Page, PaginationParams, creer_page
from app.modules.auth.dependencies import get_gestionnaire
from app.modules.utilisateurs.dependencies import get_utilisateur_service
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.utilisateurs.schemas import UtilisateurCreate, UtilisateurResponse
from app.modules.utilisateurs.service import UtilisateurService

# Gestion des comptes : gestionnaire seulement
router = APIRouter(prefix="/utilisateurs", tags=["Utilisateurs"], dependencies=[Depends(get_gestionnaire)])
ID = Path(..., ge=1, le=2_147_483_647)


@router.post("", response_model=UtilisateurResponse, status_code=status.HTTP_201_CREATED)
def creer_utilisateur(data: UtilisateurCreate, service: UtilisateurService = Depends(get_utilisateur_service)):
    return service.creer(data)


@router.get("", response_model=Page[UtilisateurResponse])
def lister_utilisateurs(
    role: RoleUtilisateur | None = Query(None),
    params: PaginationParams = Depends(),
    service: UtilisateurService = Depends(get_utilisateur_service),
):
    items, total = service.lister(role, params.page, params.size, params.sort)
    return creer_page(items, total, params)


@router.get("/{utilisateur_id}", response_model=UtilisateurResponse)
def obtenir_utilisateur(utilisateur_id: int = ID, service: UtilisateurService = Depends(get_utilisateur_service)):
    return service.obtenir(utilisateur_id)


@router.delete("/{utilisateur_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_utilisateur(
    utilisateur_id: int = ID,
    courant: Utilisateur = Depends(get_gestionnaire),
    service: UtilisateurService = Depends(get_utilisateur_service),
):
    service.supprimer(utilisateur_id, courant)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
