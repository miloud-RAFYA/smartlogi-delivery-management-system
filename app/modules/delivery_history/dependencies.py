from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.delivery_history.interfaces import DeliveryHistoryRepositoryInterface
from app.modules.delivery_history.repository import SqlAlchemyDeliveryHistoryRepository

DatabaseSession = Annotated[Session, Depends(get_db)]


def get_delivery_history_repository() -> DeliveryHistoryRepositoryInterface:
    return SqlAlchemyDeliveryHistoryRepository()


DeliveryHistoryRepository = Annotated[
    DeliveryHistoryRepositoryInterface,
    Depends(get_delivery_history_repository),
]
