from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.deliveries.model import Delivery


class DeliveryRepositoryInterface(ABC):
    @abstractmethod
    def create(self, db: Session, delivery: Delivery) -> Delivery:
        pass

    @abstractmethod
    def get_by_id(self, db: Session, delivery_id: int) -> Delivery | None:
        pass

    @abstractmethod
    def get_all(self, db: Session) -> list[Delivery]:
        pass

    @abstractmethod
    def get_by_client_id(self, db: Session, client_id: int) -> list[Delivery]:
        pass

    @abstractmethod
    def is_assigned_to_client(
        self,
        db: Session,
        delivery_id: int,
        client_id: int,
    ) -> bool:
        pass

    @abstractmethod
    def update(self, db: Session, delivery: Delivery) -> Delivery:
        pass

    @abstractmethod
    def delete(self, db: Session, delivery: Delivery) -> None:
        pass
