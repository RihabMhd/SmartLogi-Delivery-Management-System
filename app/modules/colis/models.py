from sqlalchemy import (Column, DateTime, Enum, Float, ForeignKey, Integer,
                        String, Text, func)
from sqlalchemy.orm import relationship
from app.core.database import Base
from app.modules.colis.enums import PrioriteColis, StatutColis


class Colis(Base):
    __tablename__ = "colis"
    id = Column(Integer, primary_key=True)
    numero_suivi = Column(String(30), nullable=False, unique=True)
    description = Column(Text)
    poids = Column(Float, nullable=False)
    statut = Column(Enum(StatutColis), nullable=False, default=StatutColis.CREE)
    priorite = Column(Enum(PrioriteColis), nullable=False, default=PrioriteColis.NORMALE)
    ville_destination = Column(String(100), nullable=False)
    date_creation = Column(DateTime, server_default=func.now(), nullable=False)
    chemin_preuve_livraison = Column(String(255), nullable=True)
    id_client_expediteur = Column(Integer, ForeignKey("clients_expediteurs.id"), nullable=False)
    id_destinataire = Column(Integer, ForeignKey("destinataires.id"), nullable=False)
    id_zone = Column(Integer, ForeignKey("zones.id"), nullable=False)
    id_livreur = Column(Integer, ForeignKey("livreurs.id"), nullable=True)

    client_expediteur = relationship("ClientExpediteur", back_populates="colis")
    destinataire = relationship("Destinataire", back_populates="colis")
    zone = relationship("Zone", back_populates="colis")
    livreur = relationship("Livreur", back_populates="colis")
    historique = relationship("HistoriqueLivraison", back_populates="colis",
                              cascade="all, delete-orphan")


class HistoriqueLivraison(Base):
    __tablename__ = "historique_livraisons"
    id = Column(Integer, primary_key=True)
    id_colis = Column(Integer, ForeignKey("colis.id"), nullable=False)
    statut = Column(Enum(StatutColis), nullable=False)
    date_changement = Column(DateTime, server_default=func.now(), nullable=False)
    commentaire = Column(Text, nullable=True)
    colis = relationship("Colis", back_populates="historique")