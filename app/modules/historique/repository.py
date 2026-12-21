from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.historique.interfaces import HistoriqueRepositoryInterface
from app.modules.historique.model import Historique


class SqlAlchemyHistoriqueRepository(HistoriqueRepositoryInterface):

    def create(self, db: Session, historique: Historique) -> Historique:
        db.add(historique)
        db.commit()
        db.refresh(historique)

        return historique

    def get_by_id(
        self,
        db: Session,
        historique_id: int,
    ) -> Historique | None:
        statement = select(Historique).where(Historique.id == historique_id)

        return db.execute(statement).scalar_one_or_none()

    def get_all(self, db: Session) -> list[Historique]:
        statement = select(Historique).order_by(Historique.id.desc())

        return list(db.execute(statement).scalars().all())

    def get_by_colis_id(
        self,
        db: Session,
        colis_id: int,
    ) -> list[Historique]:
        statement = (
            select(Historique)
            .where(Historique.colis_id == colis_id)
            .order_by(Historique.date_changement.desc(), Historique.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def update(self, db: Session, historique: Historique) -> Historique:
        db.commit()
        db.refresh(historique)

        return historique

    def delete(self, db: Session, historique: Historique) -> None:
        db.delete(historique)
        db.commit()
