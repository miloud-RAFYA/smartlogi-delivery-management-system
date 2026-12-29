from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.deliveries.interfaces import DeliveryRepositoryInterface
from app.modules.deliveries.repository import SqlAlchemyDeliveryRepository

DatabaseSession = Annotated[Session, Depends(get_db)]


def get_delivery_repository() -> DeliveryRepositoryInterface:
    return SqlAlchemyDeliveryRepository()


DeliveryRepository = Annotated[
    DeliveryRepositoryInterface,
    Depends(get_delivery_repository),
]
