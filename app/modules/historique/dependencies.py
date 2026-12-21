from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.historique.interfaces import HistoriqueRepositoryInterface
from app.modules.historique.repository import SqlAlchemyHistoriqueRepository


DatabaseSession = Annotated[Session, Depends(get_db)]


def get_historique_repository() -> HistoriqueRepositoryInterface:
    return SqlAlchemyHistoriqueRepository()


HistoriqueRepository = Annotated[
    HistoriqueRepositoryInterface,
    Depends(get_historique_repository),
]
