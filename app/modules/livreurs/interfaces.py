from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.livreurs.model import Livreur


class LivreurRepositoryInterface(ABC):

    @abstractmethod
    def create(self, db: Session, livreur: Livreur) -> Livreur:
        pass

    @abstractmethod
    def get_by_id(self, db: Session, livreur_id: int) -> Livreur | None:
        pass

    @abstractmethod
    def get_all(self, db: Session) -> list[Livreur]:
        pass

    @abstractmethod
    def update(self, db: Session, livreur: Livreur) -> Livreur:
        pass

    @abstractmethod
    def delete(self, db: Session, livreur: Livreur) -> None:
        pass
