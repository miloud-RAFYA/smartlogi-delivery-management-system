
from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.clients.model import Client


class ClientRepositoryInterface(ABC):

    @abstractmethod
    def create(
        self,
        db: Session,
        client: Client,
    ) -> Client:
        pass

    @abstractmethod
    def get_by_id(
        self,
        db: Session,
        client_id: int,
    ) -> Client | None:
        pass

    @abstractmethod
    def get_all(
        self,
        db: Session,
    ) -> list[Client]:
        pass

    @abstractmethod
    def update(
        self,
        db: Session,
        client: Client,
    ) -> Client:
        pass

    @abstractmethod
    def delete(
        self,
        db: Session,
        client: Client,
    ) -> None:
        pass
