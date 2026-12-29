from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.packages.interfaces import PackageRepositoryInterface
from app.modules.packages.repository import SqlAlchemyPackageRepository

DatabaseSession = Annotated[Session, Depends(get_db)]


def get_package_repository() -> PackageRepositoryInterface:
    return SqlAlchemyPackageRepository()


PackageRepository = Annotated[
    PackageRepositoryInterface,
    Depends(get_package_repository),
]
