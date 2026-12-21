from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.historique.model import Historique


class HistoriqueRepositoryInterface(ABC):

    @abstractmethod
    def create(self, db: Session, historique: Historique) -> Historique:
        pass

    @abstractmethod
    def get_by_id(self, db: Session, historique_id: int) -> Historique | None:
        pass

    @abstractmethod
    def get_all(self, db: Session) -> list[Historique]:
        pass

    @abstractmethod
    def get_by_colis_id(self, db: Session, colis_id: int) -> list[Historique]:
        pass

    @abstractmethod
    def update(self, db: Session, historique: Historique) -> Historique:
        pass

    @abstractmethod
    def delete(self, db: Session, historique: Historique) -> None:
        pass
