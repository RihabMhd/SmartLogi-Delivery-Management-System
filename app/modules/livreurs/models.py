from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base


class Livreur(Base):
    __tablename__ = "livreurs"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    telephone = Column(String(20), nullable=False)
    vehicule = Column(String(50))
    id_zone = Column(Integer, ForeignKey("zones.id"), nullable=False)
    zone = relationship("Zone", back_populates="livreurs")
    colis = relationship("Colis", back_populates="livreur")
    # Compte de connexion lié à cette fiche (0 ou 1). Une relation ne change pas la base.
    compte = relationship("Utilisateur", uselist=False)