from app.core.security import hash_password
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.schemas import UtilisateurCreate, UtilisateurResponse


def to_response(utilisateur: Utilisateur) -> UtilisateurResponse:
    return UtilisateurResponse.model_validate(utilisateur)


def to_response_list(utilisateurs: list[Utilisateur]) -> list[UtilisateurResponse]:
    return [to_response(u) for u in utilisateurs]


def to_model(data: UtilisateurCreate) -> Utilisateur:
    return Utilisateur(
        email=str(data.email).strip().lower(),
        mot_de_passe_hash=hash_password(data.mot_de_passe),
        role=data.role,
        id_livreur=data.id_livreur,
        id_client_expediteur=data.id_client_expediteur,
    )
