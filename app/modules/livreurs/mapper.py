from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurCreate, LivreurRead, LivreurUpdate


def to_read(livreur: Livreur) -> LivreurRead:
    return LivreurRead.model_validate(livreur)


def to_read_list(livreurs: list[Livreur]) -> list[LivreurRead]:
    return [to_read(l) for l in livreurs]


def to_model(data: LivreurCreate) -> Livreur:
    return Livreur(**data.model_dump())


def apply_update(livreur: Livreur, data: LivreurUpdate) -> Livreur:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(livreur, field, value)
    return livreur