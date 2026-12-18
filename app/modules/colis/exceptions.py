from app.core.exceptions import NotFoundException, ConflictException, ForbiddenException


class ColisIntrouvable(NotFoundException):
    def __init__(self, colis_id: int):
        super().__init__(f"Colis introuvable (id={colis_id})")
        
class AffectationImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)
        
class TransitionInvalide(ConflictException):
    def __init__(self, actuel, demande):
        super().__init__(f"Transition interdite : {actuel.value} -> {demande.value}")

class LivreurNonAssigne(ForbiddenException):
    def __init__(self):
        super().__init__("Seul le livreur assigné peut changer le statut")