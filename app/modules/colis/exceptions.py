from app.core.exceptions import NotFoundException


class ColisIntrouvable(NotFoundException):
    def __init__(self, colis_id: int):
        super().__init__(f"Colis introuvable (id={colis_id})")