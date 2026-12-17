from pydantic import BaseModel, ConfigDict, EmailStr, Field


class DestinataireBase(BaseModel):
    nom: str = Field(..., min_length=1, max_length=100)
    prenom: str = Field(..., min_length=1, max_length=100)
    email: EmailStr | None = Field(default=None, max_length=150)
    telephone: str = Field(..., min_length=1, max_length=20)
    adresse: str = Field(..., min_length=1, max_length=255)


class DestinataireCreate(DestinataireBase):
    pass


class DestinataireUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = Field(default=None, max_length=150)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    adresse: str | None = Field(default=None, min_length=1, max_length=255)


class DestinataireRead(DestinataireBase):
    id: int
    model_config = ConfigDict(from_attributes=True)