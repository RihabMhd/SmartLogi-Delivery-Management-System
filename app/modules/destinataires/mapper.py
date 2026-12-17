from app.modules.destinataires.models import Destinataire
from app.modules.destinataires.schemas import DestinataireCreate, DestinataireRead, DestinataireUpdate


def to_read(d: Destinataire) -> DestinataireRead:
    return DestinataireRead.model_validate(d)


def to_read_list(ds: list[Destinataire]) -> list[DestinataireRead]:
    return [to_read(d) for d in ds]


def to_model(data: DestinataireCreate) -> Destinataire:
    return Destinataire(**data.model_dump())


def apply_update(d: Destinataire, data: DestinataireUpdate) -> Destinataire:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(d, field, value)
    return d