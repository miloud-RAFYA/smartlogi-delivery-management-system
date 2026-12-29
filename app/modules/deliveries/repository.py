from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.deliveries.interfaces import DeliveryRepositoryInterface
from app.modules.deliveries.model import Delivery
from app.modules.packages.model import Package


class SqlAlchemyDeliveryRepository(DeliveryRepositoryInterface):
    def create(self, db: Session, delivery: Delivery) -> Delivery:
        db.add(delivery)
        db.commit()
        db.refresh(delivery)

        return delivery

    def get_by_id(self, db: Session, delivery_id: int) -> Delivery | None:
        statement = select(Delivery).where(Delivery.id == delivery_id)

        return db.execute(statement).scalar_one_or_none()

    def get_all(self, db: Session) -> list[Delivery]:
        statement = select(Delivery).order_by(Delivery.id.desc())

        return list(db.execute(statement).scalars().all())

    def get_by_client_id(self, db: Session, client_id: int) -> list[Delivery]:
        statement = (
            select(Delivery)
            .join(Package, Package.delivery_id == Delivery.id)
            .where(Package.client_id == client_id)
            .distinct()
            .order_by(Delivery.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def is_assigned_to_client(
        self,
        db: Session,
        delivery_id: int,
        client_id: int,
    ) -> bool:
        statement = (
            select(Delivery.id)
            .join(Package, Package.delivery_id == Delivery.id)
            .where(
                Delivery.id == delivery_id,
                Package.client_id == client_id,
            )
            .limit(1)
        )

        return db.execute(statement).scalar_one_or_none() is not None

    def update(self, db: Session, delivery: Delivery) -> Delivery:
        db.commit()
        db.refresh(delivery)

        return delivery

    def delete(self, db: Session, delivery: Delivery) -> None:
        db.delete(delivery)
        db.commit()
