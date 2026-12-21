from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings
from app.core.exceptions import UnauthorizedException

ALGORITHME = "HS256"


def hash_password(mot_de_passe: str) -> str:
    """Hash bcrypt (sel aléatoire inclus). Le mot de passe en clair n'est jamais stocké."""
    return bcrypt.hashpw(mot_de_passe.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(mot_de_passe: str, hash_stocke: str) -> bool:
    try:
        return bcrypt.checkpw(mot_de_passe.encode("utf-8"), hash_stocke.encode("utf-8"))
    except ValueError:  # hash mal formé ou mot de passe > 72 octets
        return False


def create_access_token(utilisateur_id: int, role: str) -> str:
    """Jeton signé HS256 : sub (id du compte, en texte), role, iat, exp."""
    maintenant = datetime.now(timezone.utc)
    payload = {
        "sub": str(utilisateur_id),
        "role": role,
        "iat": maintenant,
        "exp": maintenant + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=ALGORITHME)


def decode_access_token(token: str) -> dict:
    """Vérifie la signature et l'expiration, exige sub et exp. Sinon : 401."""
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[ALGORITHME],
            options={"require": ["sub", "exp"]},
        )
    except jwt.PyJWTError:
        raise UnauthorizedException("Jeton invalide ou expiré")
