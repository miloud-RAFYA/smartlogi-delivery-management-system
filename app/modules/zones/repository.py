from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.zones.interfaces import ZoneRepositoryInterface
from app.modules.zones.model import Zone


class SqlAlchemyZoneRepository(ZoneRepositoryInterface):

    def create(self, db: Session, zone: Zone) -> Zone:
        db.add(zone)
        db.commit()
        db.refresh(zone)

        return zone

    def get_by_id(self, db: Session, zone_id: int) -> Zone | None:
        statement = select(Zone).where(Zone.id == zone_id)

        return db.execute(statement).scalar_one_or_none()

    def get_by_code(self, db: Session, code: str) -> Zone | None:
        statement = select(Zone).where(Zone.code == code)

        return db.execute(statement).scalar_one_or_none()

    def get_all(self, db: Session) -> list[Zone]:
        statement = select(Zone).order_by(Zone.id.desc())

        return list(db.execute(statement).scalars().all())

    def get_all_active(self, db: Session) -> list[Zone]:
        statement = (
            select(Zone)
            .where(Zone.is_active.is_(True))
            .order_by(Zone.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def update(self, db: Session, zone: Zone) -> Zone:
        db.commit()
        db.refresh(zone)

        return zone

    def delete(self, db: Session, zone: Zone) -> None:
        db.delete(zone)
        db.commit()
