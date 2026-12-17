from app.modules.clients.models import ClientExpediteur
from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate


def to_read(client: ClientExpediteur) -> ClientRead:
    return ClientRead.model_validate(client)


def to_read_list(clients: list[ClientExpediteur]) -> list[ClientRead]:
    return [to_read(client) for client in clients]


def to_model(data: ClientCreate) -> ClientExpediteur:
    return ClientExpediteur(**data.model_dump())


def apply_update(client: ClientExpediteur, data: ClientUpdate) -> ClientExpediteur:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(client, field, value)
    return client