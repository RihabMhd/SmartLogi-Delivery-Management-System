from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.modules.auth.dependencies import get_auth_service, get_utilisateur_connecte
from app.modules.auth.service import AuthService
from app.modules.utilisateurs import mapper
from app.modules.utilisateurs.models import Utilisateur
from app.modules.utilisateurs.schemas import TokenResponse, UtilisateurResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service),
):
    # Formulaire OAuth2 : l'email est envoyé dans le champ "username"
    return service.connecter(form.username, form.password)

@router.get("/me", response_model=UtilisateurResponse)
def mon_compte(utilisateur: Utilisateur = Depends(get_utilisateur_connecte)):
    return mapper.to_response(utilisateur)
