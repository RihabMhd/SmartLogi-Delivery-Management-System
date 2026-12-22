from app.modules.clients import mapper
from app.modules.clients.exceptions import ClientIntrouvable, EmailDejaUtilise, SuppressionImpossible
from app.modules.clients.models import ClientExpediteur
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate
from app.modules.clients.service import ClientService


class ClientServiceImpl(ClientService):
    def __init__(self, repo: ClientRepository):
        self.repo = repo

    def _recuperer(self, client_id: int) -> ClientExpediteur:
        client = self.repo.chercher_par_id(client_id)
        if client is None:
            raise ClientIntrouvable(client_id)
        return client

    def obtenir(self, client_id: int) -> ClientRead:
        return mapper.to_read(self._recuperer(client_id))

    def lister(self, q: str | None = None, page: int = 1, size: int = 10, sort: str = "id") -> tuple[list[ClientRead], int]:
        clients, total = self.repo.lister(q, page, size, sort)
        return mapper.to_read_list(clients), total

    def creer(self, data: ClientCreate) -> ClientRead:
        if self.repo.chercher_par_email(data.email) is not None:
            raise EmailDejaUtilise(data.email)
        client = self.repo.ajouter(mapper.to_model(data))
        return mapper.to_read(client)

    def modifier(self, client_id: int, data: ClientUpdate) -> ClientRead:
        client = self._recuperer(client_id)
        if data.email is not None:
            autre = self.repo.chercher_par_email(data.email)
            if autre is not None and autre.id != client_id:
                raise EmailDejaUtilise(data.email)
        mapper.apply_update(client, data)
        client = self.repo.modifier(client)
        return mapper.to_read(client)

    def supprimer(self, client_id: int) -> None:
        client = self._recuperer(client_id)
        if client.compte is not None:
            raise SuppressionImpossible("Client lié à un compte : supprimez d'abord le compte")
        if self.repo.a_des_colis(client_id):
            raise SuppressionImpossible("Client lié à des colis")
        self.repo.supprimer(client)