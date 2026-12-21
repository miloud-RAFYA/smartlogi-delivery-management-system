from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.colis.model import Colis


class ColisRepositoryInterface(ABC):

    @abstractmethod
    def create(self, db: Session, colis: Colis) -> Colis:
        pass

    @abstractmethod
    def get_by_id(self, db: Session, colis_id: int) -> Colis | None:
        pass

    @abstractmethod
    def get_by_numero(self, db: Session, numero: str) -> Colis | None:
        pass

    @abstractmethod
    def get_all(self, db: Session) -> list[Colis]:
        pass

    @abstractmethod
    def update(self, db: Session, colis: Colis) -> Colis:
        pass

    @abstractmethod
    def delete(self, db: Session, colis: Colis) -> None:
        pass
