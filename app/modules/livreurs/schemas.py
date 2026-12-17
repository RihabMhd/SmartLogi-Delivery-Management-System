from pydantic import BaseModel, ConfigDict, Field


class LivreurBase(BaseModel):
    nom: str = Field(..., min_length=1, max_length=100)
    prenom: str = Field(..., min_length=1, max_length=100)
    telephone: str = Field(..., min_length=1, max_length=20)
    vehicule: str | None = Field(default=None, max_length=50)
    id_zone: int = Field(..., ge=1)


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=1, max_length=100)
    prenom: str | None = Field(default=None, min_length=1, max_length=100)
    telephone: str | None = Field(default=None, min_length=1, max_length=20)
    vehicule: str | None = Field(default=None, max_length=50)
    id_zone: int | None = Field(default=None, ge=1)


class LivreurRead(LivreurBase):
    id: int
    model_config = ConfigDict(from_attributes=True)