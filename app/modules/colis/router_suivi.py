from fastapi import APIRouter, Depends, Path

from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.schemas import SuiviRead
from app.modules.colis.service import ColisService

router = APIRouter(prefix="/suivi", tags=["Suivi public"])


@router.get("/{numero_suivi}", response_model=SuiviRead)
def suivre_colis(
    numero_suivi: str = Path(..., min_length=5, max_length=40),
    service: ColisService = Depends(get_colis_service),
):
    return service.suivre(numero_suivi)
