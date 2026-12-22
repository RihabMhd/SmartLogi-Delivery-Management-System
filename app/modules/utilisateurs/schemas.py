from datetime import datetime
from typing import Self

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from app.modules.utilisateurs.models import RoleUtilisateur


class UtilisateurCreate(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(..., min_length=8)
    role: RoleUtilisateur
    id_livreur: int | None = Field(default=None, ge=1, le=2_147_483_647)
    id_client_expediteur: int | None = Field(default=None, ge=1, le=2_147_483_647)

    @field_validator("mot_de_passe")
    @classmethod
    def limite_bcrypt(cls, v: str) -> str:
        # bcrypt coupe à 72 OCTETS (pas caractères : un "é" fait 2 octets)
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Le mot de passe ne doit pas dépasser 72 octets")
        return v

    @model_validator(mode="after")
    def role_et_fiche_coherents(self) -> Self:
        if self.role == RoleUtilisateur.LIVREUR:
            ok = self.id_livreur is not None and self.id_client_expediteur is None
        elif self.role == RoleUtilisateur.CLIENT:
            ok = self.id_client_expediteur is not None and self.id_livreur is None
        else:  # GESTIONNAIRE : aucune fiche
            ok = self.id_livreur is None and self.id_client_expediteur is None
        if not ok:
            raise ValueError(
                "Rôle et fiche incohérents : LIVREUR -> id_livreur ; CLIENT -> id_client_expediteur ; "
                "GESTIONNAIRE -> aucune fiche"
            )
        return self


class UtilisateurResponse(BaseModel):
    """Jamais de mot de passe ni de hash dans une réponse."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: RoleUtilisateur
    date_creation: datetime
    id_livreur: int | None = None
    id_client_expediteur: int | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
