from abc import ABC, abstractmethod

from sqlalchemy.orm import Session

from app.modules.delivery_history.model import DeliveryHistory


class DeliveryHistoryRepositoryInterface(ABC):
    @abstractmethod
    def create(self, db: Session, delivery_history: DeliveryHistory) -> DeliveryHistory:
        pass

    @abstractmethod
    def get_by_id(
        self, db: Session, delivery_history_id: int
    ) -> DeliveryHistory | None:
        pass

    @abstractmethod
    def get_all(self, db: Session) -> list[DeliveryHistory]:
        pass

    @abstractmethod
    def get_by_package_id(self, db: Session, package_id: int) -> list[DeliveryHistory]:
        pass

    @abstractmethod
    def get_by_client_id(self, db: Session, client_id: int) -> list[DeliveryHistory]:
        pass

    @abstractmethod
    def get_by_delivery_id(
        self,
        db: Session,
        delivery_id: int,
    ) -> list[DeliveryHistory]:
        pass

    @abstractmethod
    def update(self, db: Session, delivery_history: DeliveryHistory) -> DeliveryHistory:
        pass

    @abstractmethod
    def delete(self, db: Session, delivery_history: DeliveryHistory) -> None:
        pass
