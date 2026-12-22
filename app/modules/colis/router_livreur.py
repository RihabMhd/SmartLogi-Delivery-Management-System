from fastapi import APIRouter, Depends, File, Path, UploadFile

from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.schemas import ColisChangerStatut, ColisChangerStatutLivreur, ColisRead
from app.modules.colis.service import ColisService
from app.modules.colis.service_impl import TAILLE_MAX

router = APIRouter(prefix="/livreurs/{livreur_id}/colis", tags=["Colis (livreur)"])
ID = Path(..., ge=1, le=2_147_483_647)

@router.get("", response_model=list[ColisRead])
def lister_mes_colis(livreur_id: int = ID, service: ColisService = Depends(get_colis_service)):
    return service.lister_par_livreur(livreur_id)

@router.patch("/{colis_id}/statut", response_model=ColisRead)
def changer_statut(
    data: ColisChangerStatutLivreur,
    colis_id: int = ID,
    livreur_id: int = ID,
    service: ColisService = Depends(get_colis_service),
):
    complet = ColisChangerStatut(id_livreur=livreur_id, statut=data.statut, commentaire=data.commentaire)
    return service.changer_statut(colis_id, complet)

@router.put("/{colis_id}/preuve", response_model=ColisRead)
def ajouter_preuve(
    colis_id: int = ID,
    livreur_id: int = ID,
    fichier: UploadFile = File(...),
    service: ColisService = Depends(get_colis_service),
):
    contenu = fichier.file.read(TAILLE_MAX + 1)
    return service.ajouter_preuve(colis_id, livreur_id, fichier.content_type, contenu)