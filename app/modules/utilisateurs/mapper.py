from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.schemas import UtilisateurResponse


def to_response(utilisateur: Utilisateur) -> UtilisateurResponse:
    return UtilisateurResponse.model_validate(utilisateur)
