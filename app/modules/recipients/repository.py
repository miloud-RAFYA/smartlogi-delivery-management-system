from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.packages.model import Package
from app.modules.recipients.interfaces import (
    RecipientRepositoryInterface,
)
from app.modules.recipients.model import Recipient


class SqlAlchemyRecipientRepository(RecipientRepositoryInterface):
    def create(
        self,
        db: Session,
        recipient: Recipient,
    ) -> Recipient:
        db.add(recipient)
        db.commit()
        db.refresh(recipient)

        return recipient

    def get_by_id(
        self,
        db: Session,
        recipient_id: int,
    ) -> Recipient | None:
        statement = select(Recipient).where(Recipient.id == recipient_id)

        return db.execute(statement).scalar_one_or_none()

    def get_all(
        self,
        db: Session,
    ) -> list[Recipient]:
        statement = select(Recipient).order_by(Recipient.id.desc())

        return list(db.execute(statement).scalars().all())

    def get_by_client_id(
        self,
        db: Session,
        client_id: int,
    ) -> list[Recipient]:
        statement = (
            select(Recipient)
            .where(Recipient.client_id == client_id)
            .order_by(Recipient.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def is_assigned_to_delivery(
        self,
        db: Session,
        recipient_id: int,
        delivery_id: int,
    ) -> bool:
        statement = (
            select(Recipient.id)
            .join(Package, Package.recipient_id == Recipient.id)
            .where(
                Recipient.id == recipient_id,
                Package.delivery_id == delivery_id,
            )
            .limit(1)
        )

        return db.execute(statement).scalar_one_or_none() is not None

    def update(
        self,
        db: Session,
        recipient: Recipient,
    ) -> Recipient:
        db.commit()
        db.refresh(recipient)

        return recipient

    def delete(
        self,
        db: Session,
        recipient: Recipient,
    ) -> None:
        db.delete(recipient)
        db.commit()
