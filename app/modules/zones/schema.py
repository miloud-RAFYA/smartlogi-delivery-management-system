from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ZoneCreate(BaseModel):
    nom: str = Field(min_length=2, max_length=100)
    code: str = Field(min_length=2, max_length=50)
    ville: str = Field(min_length=2, max_length=100)
    description: str | None = None
    is_active: bool = True


class ZoneUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    code: str | None = Field(default=None, min_length=2, max_length=50)
    ville: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = None
    is_active: bool | None = None


class ZoneResponse(BaseModel):
    id: int
    nom: str
    code: str
    ville: str
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
