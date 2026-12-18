from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.clients.dependencies import get_client_service
from app.modules.clients.service import ClientService
from app.modules.colis.repository_impl import SqlAlchemyColisRepository
from app.modules.colis.service import ColisService
from app.modules.colis.service_impl import ColisServiceImpl
from app.modules.destinataires.dependencies import get_destinataire_service
from app.modules.destinataires.service import DestinataireService
from app.modules.livreurs.dependencies import get_livreur_service
from app.modules.livreurs.service import LivreurService
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService


def get_colis_service(
    db: Session = Depends(get_db),
    client_service: ClientService = Depends(get_client_service),
    destinataire_service: DestinataireService = Depends(get_destinataire_service),
    zone_service: ZoneService = Depends(get_zone_service),
    livreur_service: LivreurService = Depends(get_livreur_service),
) -> ColisService:
    return ColisServiceImpl(
        SqlAlchemyColisRepository(db),
        client_service,
        destinataire_service,
        zone_service,
        livreur_service,
    )