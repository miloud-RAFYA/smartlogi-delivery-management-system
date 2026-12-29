from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class DeliveryCreate(BaseModel):
    last_name: str = Field(min_length=2, max_length=100)
    first_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    vehicle: str = Field(min_length=2, max_length=100)
    zone_id: int = Field(gt=0)
    is_active: bool = True


class DeliveryUpdate(BaseModel):
    last_name: str | None = Field(default=None, min_length=2, max_length=100)
    first_name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    vehicle: str | None = Field(default=None, min_length=2, max_length=100)
    zone_id: int | None = Field(default=None, gt=0)
    is_active: bool | None = None


class DeliveryResponse(BaseModel):
    id: int
    last_name: str
    first_name: str
    email: EmailStr
    vehicle: str
    zone_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
