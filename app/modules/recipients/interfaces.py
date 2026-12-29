from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.recipients.model import Recipient


class RecipientRepositoryInterface(ABC):
    @abstractmethod
    def create(
        self,
        db: Session,
        recipient: Recipient,
    ) -> Recipient:
        pass

    @abstractmethod
    def get_by_id(
        self,
        db: Session,
        recipient_id: int,
    ) -> Recipient | None:
        pass

    @abstractmethod
    def get_all(
        self,
        db: Session,
    ) -> list[Recipient]:
        pass

    @abstractmethod
    def get_by_client_id(
        self,
        db: Session,
        client_id: int,
    ) -> list[Recipient]:
        pass

    @abstractmethod
    def is_assigned_to_delivery(
        self,
        db: Session,
        recipient_id: int,
        delivery_id: int,
    ) -> bool:
        pass

    @abstractmethod
    def update(
        self,
        db: Session,
        recipient: Recipient,
    ) -> Recipient:
        pass

    @abstractmethod
    def delete(
        self,
        db: Session,
        recipient: Recipient,
    ) -> None:
        pass
