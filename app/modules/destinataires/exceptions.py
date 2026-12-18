from app.core.exceptions import ConflictException, NotFoundException


class DestinataireIntrouvable(NotFoundException):
    def __init__(self, destinataire_id: int):
        super().__init__(f"Destinataire introuvable (id={destinataire_id})")


class SuppressionImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)
