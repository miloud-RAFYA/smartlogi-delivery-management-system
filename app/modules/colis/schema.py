from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ColisCreate(BaseModel):
    numero: str = Field(min_length=2, max_length=50)
    description: str | None = None
    poids: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    statut: str = Field(default="en_attente", min_length=2, max_length=30)
    priorite: str = Field(default="normale", min_length=2, max_length=20)
    ville_destination: str = Field(min_length=2, max_length=100)
    preuve_livraison: str | None = None
    client_id: int = Field(gt=0)
    destinataire_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)
    livreur_id: int | None = Field(default=None, gt=0)


class ColisUpdate(BaseModel):
    numero: str | None = Field(default=None, min_length=2, max_length=50)
    description: str | None = None
    poids: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    statut: str | None = Field(default=None, min_length=2, max_length=30)
    priorite: str | None = Field(default=None, min_length=2, max_length=20)
    ville_destination: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )
    preuve_livraison: str | None = None
    client_id: int | None = Field(default=None, gt=0)
    destinataire_id: int | None = Field(default=None, gt=0)
    zone_id: int | None = Field(default=None, gt=0)
    livreur_id: int | None = Field(default=None, gt=0)


class ColisResponse(BaseModel):
    id: int
    numero: str
    description: str | None
    poids: Decimal
    statut: str
    priorite: str
    ville_destination: str
    date_creation: datetime
    preuve_livraison: str | None
    client_id: int
    destinataire_id: int
    zone_id: int
    livreur_id: int | None

    model_config = ConfigDict(from_attributes=True)
