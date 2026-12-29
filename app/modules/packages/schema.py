from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PackageCreate(BaseModel):
    tracking_number: str = Field(min_length=2, max_length=50)
    description: str | None = None
    weight: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    status: str = Field(default="pending", min_length=2, max_length=30)
    priority: str = Field(default="normal", min_length=2, max_length=20)
    destination_city: str = Field(min_length=2, max_length=100)
    delivery_proof: str | None = None
    client_id: int = Field(gt=0)
    recipient_id: int = Field(gt=0)
    zone_id: int = Field(gt=0)
    delivery_id: int | None = Field(default=None, gt=0)


class PackageUpdate(BaseModel):
    tracking_number: str | None = Field(default=None, min_length=2, max_length=50)
    description: str | None = None
    weight: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
    )
    status: str | None = Field(default=None, min_length=2, max_length=30)
    priority: str | None = Field(default=None, min_length=2, max_length=20)
    destination_city: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )
    delivery_proof: str | None = None
    client_id: int | None = Field(default=None, gt=0)
    recipient_id: int | None = Field(default=None, gt=0)
    zone_id: int | None = Field(default=None, gt=0)
    delivery_id: int | None = Field(default=None, gt=0)


class PackageResponse(BaseModel):
    id: int
    tracking_number: str
    description: str | None
    weight: Decimal
    status: str
    priority: str
    destination_city: str
    created_at: datetime
    delivery_proof: str | None
    client_id: int
    recipient_id: int
    zone_id: int
    delivery_id: int | None

    model_config = ConfigDict(from_attributes=True)
