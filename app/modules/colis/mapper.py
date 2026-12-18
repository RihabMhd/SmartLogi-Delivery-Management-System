from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.schemas import ColisCreate, ColisRead, ColisUpdate, HistoriqueRead


def to_read(colis: Colis) -> ColisRead:
    return ColisRead.model_validate(colis)


def to_read_list(colis_list: list[Colis]) -> list[ColisRead]:
    return [to_read(c) for c in colis_list]


def to_model(data: ColisCreate, numero_suivi: str) -> Colis:
    return Colis(numero_suivi=numero_suivi, **data.model_dump())


def historique_to_read_list(lignes: list[HistoriqueLivraison]) -> list[HistoriqueRead]:
    return [HistoriqueRead.model_validate(l) for l in lignes]


def apply_update(colis: Colis, data: ColisUpdate) -> Colis:
    for champ, valeur in data.model_dump(exclude_none=True).items():
        setattr(colis, champ, valeur)
    return colis
