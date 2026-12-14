from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base


class Zone(Base):
    __tablename__ = "zones"
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    code_postal = Column(String(10), nullable=False, unique=True)
    livreurs = relationship("Livreur", back_populates="zone")
    colis = relationship("Colis", back_populates="zone")