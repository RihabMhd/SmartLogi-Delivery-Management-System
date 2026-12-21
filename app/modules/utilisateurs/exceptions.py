from app.core.exceptions import ConflictException, NotFoundException


class UtilisateurIntrouvable(NotFoundException):
    def __init__(self, utilisateur_id: int):
        super().__init__(f"Compte introuvable (id={utilisateur_id})")


class EmailCompteDejaUtilise(ConflictException):
    def __init__(self, email: str):
        super().__init__(f"Un compte existe déjà avec l'email {email}")
