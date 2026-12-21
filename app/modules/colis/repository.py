from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.colis.interfaces import ColisRepositoryInterface
from app.modules.colis.model import Colis


class SqlAlchemyColisRepository(ColisRepositoryInterface):

    def create(self, db: Session, colis: Colis) -> Colis:
        db.add(colis)
        db.commit()
        db.refresh(colis)

        return colis

    def get_by_id(self, db: Session, colis_id: int) -> Colis | None:
        statement = select(Colis).where(Colis.id == colis_id)

        return db.execute(statement).scalar_one_or_none()

    def get_by_numero(self, db: Session, numero: str) -> Colis | None:
        statement = select(Colis).where(Colis.numero == numero)

        return db.execute(statement).scalar_one_or_none()

    def get_all(self, db: Session) -> list[Colis]:
        statement = select(Colis).order_by(Colis.id.desc())

        return list(db.execute(statement).scalars().all())

    def update(self, db: Session, colis: Colis) -> Colis:
        db.commit()
        db.refresh(colis)

        return colis

    def delete(self, db: Session, colis: Colis) -> None:
        db.delete(colis)
        db.commit()