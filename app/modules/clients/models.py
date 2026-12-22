from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base


class ClientExpediteur(Base):
    __tablename__ = "clients_expediteurs"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False) #required (nullable=False means the value can't be empty)
    prenom = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False, unique=True)
    telephone = Column(String(20), nullable=False)
    adresse = Column(String(255), nullable=False)
    colis = relationship("Colis", back_populates="client_expediteur")
    compte = relationship("Utilisateur", uselist=False)  # compte de connexion lié (0 ou 1) # One client has many parcels;