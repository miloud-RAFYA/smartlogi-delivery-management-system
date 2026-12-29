from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.recipients.interfaces import (
    RecipientRepositoryInterface,
)
from app.modules.recipients.repository import (
    SqlAlchemyRecipientRepository,
)

# Dependency: Database session
DatabaseSession = Annotated[
    Session,
    Depends(get_db),
]


# Dependency: Recipient repository
def get_recipient_repository() -> RecipientRepositoryInterface:
    return SqlAlchemyRecipientRepository()


RecipientRepository = Annotated[
    RecipientRepositoryInterface,
    Depends(get_recipient_repository),
]
