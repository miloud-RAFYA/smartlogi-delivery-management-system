
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.destinataires.interfaces import (
    DestinataireRepositoryInterface,
)
from app.modules.destinataires.model import Destinataire


class SqlAlchemyDestinataireRepository(
    DestinataireRepositoryInterface
):

    def create(
        self,
        db: Session,
        destinataire: Destinataire,
    ) -> Destinataire:
        db.add(destinataire)
        db.commit()
        db.refresh(destinataire)

        return destinataire

    def get_by_id(
        self,
        db: Session,
        destinataire_id: int,
    ) -> Destinataire | None:
        statement = select(Destinataire).where(
            Destinataire.id == destinataire_id
        )

        return db.execute(statement).scalar_one_or_none()

    def get_all(
        self,
        db: Session,
    ) -> list[Destinataire]:
        statement = select(Destinataire).order_by(
            Destinataire.id.desc()
        )

        return list(db.execute(statement).scalars().all())

    def get_by_client_id(
        self,
        db: Session,
        client_id: int,
    ) -> list[Destinataire]:
        statement = (
            select(Destinataire)
            .where(Destinataire.client_id == client_id)
            .order_by(Destinataire.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def update(
        self,
        db: Session,
        destinataire: Destinataire,
    ) -> Destinataire:
        db.commit()
        db.refresh(destinataire)

        return destinataire

    def delete(
        self,
        db: Session,
        destinataire: Destinataire,
    ) -> None:
        db.delete(destinataire)
        db.commit()
