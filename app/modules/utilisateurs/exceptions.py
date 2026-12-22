from app.core.exceptions import ConflictException, NotFoundException


class UtilisateurIntrouvable(NotFoundException):
    def __init__(self, utilisateur_id: int):
        super().__init__(f"Compte introuvable (id={utilisateur_id})")


class EmailCompteDejaUtilise(ConflictException):
    def __init__(self, email: str):
        super().__init__(f"Un compte existe déjà avec l'email {email}")


class FicheDejaLiee(ConflictException):
    def __init__(self):
        super().__init__("Cette fiche a déjà un compte")


class SuppressionCompteImpossible(ConflictException):
    def __init__(self, message: str):
        super().__init__(message)
