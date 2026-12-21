from app.core.security import create_access_token, verify_password
from app.modules.auth.exceptions import IdentifiantsInvalides
from app.modules.utilisateurs.repository import UtilisateurRepository
from app.modules.utilisateurs.schemas import TokenResponse


class AuthService:
    def __init__(self, repository: UtilisateurRepository):
        self.repository = repository

    def connecter(self, email: str, mot_de_passe: str) -> TokenResponse:
        utilisateur = self.repository.chercher_par_email(email)
        if utilisateur is None or not verify_password(mot_de_passe, utilisateur.mot_de_passe_hash):
            raise IdentifiantsInvalides()
        token = create_access_token(utilisateur.id, utilisateur.role.value)
        return TokenResponse(access_token=token)
