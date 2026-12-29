from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.packages.model import Package


class PackageRepositoryInterface(ABC):
    @abstractmethod
    def create(self, db: Session, package: Package) -> Package:
        pass

    @abstractmethod
    def get_by_id(self, db: Session, package_id: int) -> Package | None:
        pass

    @abstractmethod
    def get_by_tracking_number(
        self, db: Session, tracking_number: str
    ) -> Package | None:
        pass

    @abstractmethod
    def get_all(self, db: Session) -> list[Package]:
        pass

    @abstractmethod
    def get_by_client_id(self, db: Session, client_id: int) -> list[Package]:
        pass

    @abstractmethod
    def get_by_delivery_id(self, db: Session, delivery_id: int) -> list[Package]:
        pass

    @abstractmethod
    def update(self, db: Session, package: Package) -> Package:
        pass

    @abstractmethod
    def delete(self, db: Session, package: Package) -> None:
        pass
