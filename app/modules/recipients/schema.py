from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RecipientCreate(BaseModel):
    client_id: int = Field(gt=0)

    last_name: str = Field(
        min_length=2,
        max_length=100,
    )

    first_name: str = Field(
        min_length=2,
        max_length=100,
    )

    phone: str = Field(
        min_length=8,
        max_length=20,
    )

    address: str = Field(
        min_length=5,
    )

    city: str = Field(
        min_length=2,
        max_length=100,
    )


class RecipientUpdate(BaseModel):
    client_id: int | None = Field(default=None, gt=0)

    last_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    first_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    phone: str | None = Field(
        default=None,
        min_length=8,
        max_length=20,
    )

    address: str | None = Field(
        default=None,
        min_length=5,
    )

    city: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )


class RecipientResponse(BaseModel):
    id: int
    client_id: int
    last_name: str
    first_name: str
    phone: str
    address: str
    city: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
