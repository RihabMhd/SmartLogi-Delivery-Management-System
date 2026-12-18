from fastapi import APIRouter, Depends, Path, Query, status

from app.core.pagination import Page, PaginationParams, creer_page
from app.modules.clients.dependencies import get_client_service
from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate
from app.modules.clients.service import ClientService

router = APIRouter(prefix="/clients", tags=["Clients"])
ID = Path(..., ge=1, le=2_147_483_647)


@router.get("", response_model=Page[ClientRead])
def lister_clients(
    q: str | None = Query(None, description="Mot-clé (nom, prénom, email, téléphone)"),
    params: PaginationParams = Depends(),
    service: ClientService = Depends(get_client_service),
):
    items, total = service.lister(q, params.page, params.size, params.sort)
    return creer_page(items, total, params)


@router.get("/{client_id}", response_model=ClientRead)
def obtenir_client(client_id: int = ID, service: ClientService = Depends(get_client_service)):
    return service.obtenir(client_id)


@router.post("", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
def creer_client(data: ClientCreate, service: ClientService = Depends(get_client_service)):
    return service.creer(data)


@router.patch("/{client_id}", response_model=ClientRead)
def modifier_client(data: ClientUpdate, client_id: int = ID, service: ClientService = Depends(get_client_service)):
    return service.modifier(client_id, data)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def supprimer_client(client_id: int = ID, service: ClientService = Depends(get_client_service)):
    service.supprimer(client_id)