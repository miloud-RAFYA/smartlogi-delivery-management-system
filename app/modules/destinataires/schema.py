
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DestinataireCreate(BaseModel):
    client_id: int = Field(gt=0)

    nom: str = Field(
        min_length=2,
        max_length=100,
    )

    prenom: str = Field(
        min_length=2,
        max_length=100,
    )

    telephone: str = Field(
        min_length=8,
        max_length=20,
    )

    adresse: str = Field(
        min_length=5,
    )

    ville: str = Field(
        min_length=2,
        max_length=100,
    )


class DestinataireUpdate(BaseModel):
    client_id: int | None = Field(default=None, gt=0)

    nom: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    prenom: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    telephone: str | None = Field(
        default=None,
        min_length=8,
        max_length=20,
    )

    adresse: str | None = Field(
        default=None,
        min_length=5,
    )

    ville: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )


class DestinataireResponse(BaseModel):
    id: int
    client_id: int
    nom: str
    prenom: str
    telephone: str
    adresse: str
    ville: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
