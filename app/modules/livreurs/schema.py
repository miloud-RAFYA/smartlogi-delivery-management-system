from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class LivreurCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    email: EmailStr
    vehicule: str = Field(min_length=2, max_length=100)
    zone_id: int = Field(gt=0)
    is_active: bool = True


class LivreurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    vehicule: str | None = Field(default=None, min_length=2, max_length=100)
    zone_id: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class LivreurResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    email: EmailStr
    vehicule: str
    zone_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
