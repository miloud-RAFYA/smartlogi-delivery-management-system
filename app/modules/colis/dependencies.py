from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.interfaces import ColisRepositoryInterface
from app.modules.colis.repository import SqlAlchemyColisRepository


DatabaseSession = Annotated[Session, Depends(get_db)]


def get_colis_repository() -> ColisRepositoryInterface:
    return SqlAlchemyColisRepository()


ColisRepository = Annotated[
    ColisRepositoryInterface,
    Depends(get_colis_repository),
]
