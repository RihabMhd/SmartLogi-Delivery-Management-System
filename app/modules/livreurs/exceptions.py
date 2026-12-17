from app.core.exceptions import NotFoundException


class LivreurIntrouvable(NotFoundException):
    def __init__(self, livreur_id: int):
        super().__init__(f"Livreur introuvable (id={livreur_id})")