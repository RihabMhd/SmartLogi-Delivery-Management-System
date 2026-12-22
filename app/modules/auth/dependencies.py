from fastapi import Depends, Path
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.core.security import decode_access_token
from app.modules.auth.service import AuthService
from app.modules.utilisateurs.models import Utilisateur, RoleUtilisateur
from app.modules.utilisateurs.repository_impl import SqlAlchemyUtilisateurRepository

from fastapi.security import OAuth2PasswordBearer
#it reads the token from the request header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)

def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(SqlAlchemyUtilisateurRepository(db))

def get_utilisateur_connecte(token: str | None = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> Utilisateur:
    #no token -> stop
    if not token:
        raise UnauthorizedException("Authentification requise")
    
    #open and check if the token is fake or expired , if it is good it returns a dict
    payload = decode_access_token(token)
    
    #take the account number 
    utilisateur_id = int(payload["sub"])
    
    #find the account in the database
    utilisateur = SqlAlchemyUtilisateurRepository(db).chercher_par_id(utilisateur_id)
    
    #no account found -> stop
    if utilisateur is None :
        raise UnauthorizedException("Compte introuvable")
    
    return utilisateur

def get_gestionnaire(utilisateur: Utilisateur = Depends(get_utilisateur_connecte)) -> Utilisateur:
    if utilisateur.role != RoleUtilisateur.GESTIONNAIRE:
        raise ForbiddenException("Réservé aux gestionnaires")
    return utilisateur

def get_livreur_proprietaire(livreur_id: int = Path(..., ge=1, le=2_147_483_647), utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if utilisateur.role != RoleUtilisateur.LIVREUR:
        raise ForbiddenException("Réservé aux livreurs")
    if utilisateur.id_livreur != livreur_id:
        raise ForbiddenException("Vous ne pouvez agir que sur votre propre fiche")
    return utilisateur

def get_client_proprietaire(client_id: int = Path(..., ge=1, le=2_147_483_647), utilisateur: Utilisateur = Depends(get_utilisateur_connecte),
) -> Utilisateur:
    if utilisateur.role != RoleUtilisateur.CLIENT:
        raise ForbiddenException("Réservé aux clients")
    if utilisateur.id_client_expediteur != client_id:
        raise ForbiddenException("Vous ne pouvez agir que sur votre propre fiche")
    return utilisateur

def get_gestionnaire_ou_client(utilisateur: Utilisateur = Depends(get_utilisateur_connecte)) -> Utilisateur:
    if utilisateur.role not in (RoleUtilisateur.CLIENT, RoleUtilisateur.GESTIONNAIRE):
        raise ForbiddenException("Réservé aux gestionnaires et aux clients")
    return utilisateur
