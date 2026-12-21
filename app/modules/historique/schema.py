from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class HistoriqueCreate(BaseModel):
    colis_id: int = Field(gt=0)
    statut: str = Field(min_length=2, max_length=30)
    commentaire: str | None = None


class HistoriqueUpdate(BaseModel):
    colis_id: int | None = Field(default=None, gt=0)
    statut: str | None = Field(default=None, min_length=2, max_length=30)
    commentaire: str | None = None


class HistoriqueResponse(BaseModel):
    id: int
    colis_id: int
    statut: str
    date_changement: datetime
    commentaire: str | None

    model_config = ConfigDict(from_attributes=True)
