from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.zones.interfaces import ZoneRepositoryInterface
from app.modules.zones.repository import SqlAlchemyZoneRepository


DatabaseSession = Annotated[
    Session,
    Depends(get_db),
]


def get_zone_repository() -> ZoneRepositoryInterface:
    return SqlAlchemyZoneRepository()


ZoneRepository = Annotated[
    ZoneRepositoryInterface,
    Depends(get_zone_repository),
]
