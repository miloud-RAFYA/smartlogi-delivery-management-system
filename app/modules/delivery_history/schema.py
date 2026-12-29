from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DeliveryHistoryCreate(BaseModel):
    package_id: int = Field(gt=0)
    status: str = Field(min_length=2, max_length=30)
    comment: str | None = None


class DeliveryHistoryUpdate(BaseModel):
    package_id: int | None = Field(default=None, gt=0)
    status: str | None = Field(default=None, min_length=2, max_length=30)
    comment: str | None = None


class DeliveryHistoryResponse(BaseModel):
    id: int
    package_id: int
    status: str
    changed_at: datetime
    comment: str | None

    model_config = ConfigDict(from_attributes=True)
