from app.core.exceptions import BusinessRuleException, ConflictException, ForbiddenException, NotFoundException


class ColisIntrouvable(NotFoundException):
    def __init__(self, colis_id: int | str):
        super().__init__(f"Colis introuvable ({colis_id})")
        
class AffectationImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)
        
class TransitionInvalide(ConflictException):
    def __init__(self, actuel, demande):
        super().__init__(f"Transition interdite : {actuel.value} -> {demande.value}")

class LivreurNonAssigne(ForbiddenException):
    def __init__(self):
        super().__init__("Seul le livreur assigné peut changer le statut")


class PreuveManquante(ConflictException):
    def __init__(self):
        super().__init__("Une preuve de livraison est requise pour passer à LIVRE")


class StatutIncorrect(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)


class ModificationInterdite(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)


class SuppressionImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)


class FichierInvalide(BusinessRuleException):
    def __init__(self, message: str):
        super().__init__(message)
