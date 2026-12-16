from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneCreate, ZoneRead, ZoneUpdate


def to_read(zone: Zone) -> ZoneRead:
    return ZoneRead.model_validate(zone)


def to_read_list(zones: list[Zone]) -> list[ZoneRead]:
    return [to_read(zone) for zone in zones]


def to_model(data: ZoneCreate) -> Zone:
    return Zone(**data.model_dump())


def apply_update(zone: Zone, data: ZoneUpdate) -> Zone:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(zone, field, value)
    return zone