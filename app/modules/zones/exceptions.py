from app.core.exceptions import NotFoundException, ConflictException

class ZoneIntrouvable(NotFoundException):
    def __init__(self, zone_id: int):
        super().__init__(f"Zone introuvable (id={zone_id})")


class CodePostalDejaUtilise(ConflictException):
    def __init__(self, code_postal: str):
        super().__init__(f"Le code postal {code_postal} est déjà utilisé")


class SuppressionImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)
