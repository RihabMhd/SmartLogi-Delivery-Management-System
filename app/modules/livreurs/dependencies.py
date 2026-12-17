from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.livreurs.repository_impl import SqlAlchemyLivreurRepository
from app.modules.livreurs.service import LivreurService
from app.modules.livreurs.service_impl import LivreurServiceImpl
from app.modules.zones.dependencies import get_zone_service
from app.modules.zones.service import ZoneService


def get_livreur_service(
    db: Session = Depends(get_db),
    zone_service: ZoneService = Depends(get_zone_service),
) -> LivreurService:
    return LivreurServiceImpl(SqlAlchemyLivreurRepository(db), zone_service)