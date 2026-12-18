from app.core.exceptions import ConflictException, NotFoundException


class ClientIntrouvable(NotFoundException):
    def __init__(self, client_id: int):
        super().__init__(f"Client introuvable (id={client_id})")


class EmailDejaUtilise(ConflictException):
    def __init__(self, email: str):
        super().__init__(f"L'email {email} est déjà utilisé")


class SuppressionImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)
