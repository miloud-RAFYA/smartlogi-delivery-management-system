from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClientCreate(BaseModel):
    last_name: str = Field(min_length=2, max_length=100)
    first_name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=8, max_length=20)
    email: EmailStr | None = None
    address: str | None = None


class ClientUpdate(BaseModel):
    last_name: str | None = Field(default=None, min_length=2, max_length=100)
    first_name: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, min_length=8, max_length=20)
    email: EmailStr | None = None
    address: str | None = None


class ClientResponse(BaseModel):
    id: int
    last_name: str
    first_name: str
    phone: str
    email: EmailStr | None
    address: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
