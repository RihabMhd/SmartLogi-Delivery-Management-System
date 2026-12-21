from app.core.exceptions import UnauthorizedException


class IdentifiantsInvalides(UnauthorizedException):
    """Même message pour un email inconnu et un mauvais mot de passe :
    on ne révèle pas quels emails existent."""

    def __init__(self):
        super().__init__("Email ou mot de passe incorrect")
