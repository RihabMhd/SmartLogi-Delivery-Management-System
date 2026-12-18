from app.core.exceptions import NotFoundException, ConflictException


class ColisIntrouvable(NotFoundException):
    def __init__(self, colis_id: int):
        super().__init__(f"Colis introuvable (id={colis_id})")
        
class AffectationImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)