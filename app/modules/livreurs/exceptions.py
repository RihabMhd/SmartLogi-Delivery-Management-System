from app.core.exceptions import ConflictException, NotFoundException


class LivreurIntrouvable(NotFoundException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Livreur introuvable (id={livreur_id})")


class SuppressionImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)


class ZoneVerrouillee(ConflictException):
    def __init__(self):
        super().__init__("Zone verrouillée : le livreur a des colis non livrés")
