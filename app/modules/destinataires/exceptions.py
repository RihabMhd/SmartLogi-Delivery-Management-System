from app.core.exceptions import NotFoundException


class DestinataireIntrouvable(NotFoundException):
    def __init__(self, destinataire_id: int):
        super().__init__(f"Destinataire introuvable (id={destinataire_id})")