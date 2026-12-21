from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.zones.model import Zone


class ZoneRepositoryInterface(ABC):

    @abstractmethod
    def create(self, db: Session, zone: Zone) -> Zone:
        pass

    @abstractmethod
    def get_by_id(self, db: Session, zone_id: int) -> Zone | None:
        pass

    @abstractmethod
    def get_by_code(self, db: Session, code: str) -> Zone | None:
        pass

    @abstractmethod
    def get_all(self, db: Session) -> list[Zone]:
        pass

    @abstractmethod
    def get_all_active(self, db: Session) -> list[Zone]:
        pass

    @abstractmethod
    def update(self, db: Session, zone: Zone) -> Zone:
        pass

    @abstractmethod
    def delete(self, db: Session, zone: Zone) -> None:
        pass
