import enum

from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, String, func

from app.core.database import Base


class RoleUtilisateur(str, enum.Enum):
    GESTIONNAIRE = "GESTIONNAIRE"
    LIVREUR = "LIVREUR"
    CLIENT = "CLIENT"


class Utilisateur(Base):
    """Un compte pour se connecter. Séparé de la fiche métier (livreur / client)."""

    __tablename__ = "utilisateurs"
    id = Column(Integer, primary_key=True)
    email = Column(String(150), nullable=False, unique=True)  # toujours en minuscules
    mot_de_passe_hash = Column(String(255), nullable=False)
    role = Column(Enum(RoleUtilisateur, name="role_utilisateur"), nullable=False)
    date_creation = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    # Un compte LIVREUR remplit id_livreur, un compte CLIENT remplit id_client_expediteur,
    # un GESTIONNAIRE ne remplit ni l'un ni l'autre.
    id_livreur = Column(Integer, ForeignKey("livreurs.id", ondelete="RESTRICT"), unique=True, nullable=True)
    id_client_expediteur = Column(
        Integer, ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"), unique=True, nullable=True
    )
