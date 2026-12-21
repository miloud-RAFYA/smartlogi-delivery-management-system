
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.clients.repository import SqlAlchemyClientRepository


# Dependency: Database session
DatabaseSession = Annotated[
    Session,
    Depends(get_db),
]


# Dependency: Client repository
def get_client_repository() -> ClientRepositoryInterface:
    return SqlAlchemyClientRepository()


ClientRepository = Annotated[
    ClientRepositoryInterface,
    Depends(get_client_repository),
]
