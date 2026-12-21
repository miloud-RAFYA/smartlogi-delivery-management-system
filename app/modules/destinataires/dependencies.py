
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.modules.destinataires.interfaces import (
    DestinataireRepositoryInterface,
)
from app.modules.destinataires.repository import (
    SqlAlchemyDestinataireRepository,
)


# Dependency: Database session
DatabaseSession = Annotated[
    Session,
    Depends(get_db),
]


# Dependency: Destinataire repository
def get_destinataire_repository() -> DestinataireRepositoryInterface:
    return SqlAlchemyDestinataireRepository()


DestinataireRepository = Annotated[
    DestinataireRepositoryInterface,
    Depends(get_destinataire_repository),
]
