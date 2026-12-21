
from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.destinataires.model import Destinataire


class DestinataireRepositoryInterface(ABC):

    @abstractmethod
    def create(
        self,
        db: Session,
        destinataire: Destinataire,
    ) -> Destinataire:
        pass

    @abstractmethod
    def get_by_id(
        self,
        db: Session,
        destinataire_id: int,
    ) -> Destinataire | None:
        pass

    @abstractmethod
    def get_all(
        self,
        db: Session,
    ) -> list[Destinataire]:
        pass

    @abstractmethod
    def get_by_client_id(
        self,
        db: Session,
        client_id: int,
    ) -> list[Destinataire]:
        pass

    @abstractmethod
    def update(
        self,
        db: Session,
        destinataire: Destinataire,
    ) -> Destinataire:
        pass

    @abstractmethod
    def delete(
        self,
        db: Session,
        destinataire: Destinataire,
    ) -> None:
        pass
