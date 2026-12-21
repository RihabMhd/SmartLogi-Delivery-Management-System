from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.modules.utilisateurs.models import RoleUtilisateur


class UtilisateurResponse(BaseModel):
    """Jamais de mot de passe ni de hash dans une réponse."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: RoleUtilisateur
    date_creation: datetime
    id_livreur: int | None = None
    id_client_expediteur: int | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
