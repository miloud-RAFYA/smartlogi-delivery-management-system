from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.delivery_history.interfaces import DeliveryHistoryRepositoryInterface
from app.modules.delivery_history.model import DeliveryHistory
from app.modules.packages.model import Package


class SqlAlchemyDeliveryHistoryRepository(DeliveryHistoryRepositoryInterface):
    def create(self, db: Session, delivery_history: DeliveryHistory) -> DeliveryHistory:
        db.add(delivery_history)
        db.commit()
        db.refresh(delivery_history)

        return delivery_history

    def get_by_id(
        self,
        db: Session,
        delivery_history_id: int,
    ) -> DeliveryHistory | None:
        statement = select(DeliveryHistory).where(
            DeliveryHistory.id == delivery_history_id
        )

        return db.execute(statement).scalar_one_or_none()

    def get_all(self, db: Session) -> list[DeliveryHistory]:
        statement = select(DeliveryHistory).order_by(DeliveryHistory.id.desc())

        return list(db.execute(statement).scalars().all())

    def get_by_package_id(
        self,
        db: Session,
        package_id: int,
    ) -> list[DeliveryHistory]:
        statement = (
            select(DeliveryHistory)
            .where(DeliveryHistory.package_id == package_id)
            .order_by(DeliveryHistory.changed_at.desc(), DeliveryHistory.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def get_by_client_id(self, db: Session, client_id: int) -> list[DeliveryHistory]:
        statement = (
            select(DeliveryHistory)
            .join(Package, DeliveryHistory.package_id == Package.id)
            .where(Package.client_id == client_id)
            .order_by(DeliveryHistory.changed_at.desc(), DeliveryHistory.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def get_by_delivery_id(
        self,
        db: Session,
        delivery_id: int,
    ) -> list[DeliveryHistory]:
        statement = (
            select(DeliveryHistory)
            .join(Package, DeliveryHistory.package_id == Package.id)
            .where(Package.delivery_id == delivery_id)
            .order_by(DeliveryHistory.changed_at.desc(), DeliveryHistory.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def update(self, db: Session, delivery_history: DeliveryHistory) -> DeliveryHistory:
        db.commit()
        db.refresh(delivery_history)

        return delivery_history

    def delete(self, db: Session, delivery_history: DeliveryHistory) -> None:
        db.delete(delivery_history)
        db.commit()
