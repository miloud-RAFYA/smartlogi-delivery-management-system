from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.livreurs.interfaces import LivreurRepositoryInterface
from app.modules.livreurs.repository import SqlAlchemyLivreurRepository
from app.modules.zones.dependencies import ZoneRepository


DatabaseSession = Annotated[Session, Depends(get_db)]


def get_livreur_repository() -> LivreurRepositoryInterface:
    return SqlAlchemyLivreurRepository()


LivreurRepository = Annotated[
    LivreurRepositoryInterface,
    Depends(get_livreur_repository),
]
