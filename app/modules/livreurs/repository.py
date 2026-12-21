from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.livreurs.interfaces import LivreurRepositoryInterface
from app.modules.livreurs.model import Livreur


class SqlAlchemyLivreurRepository(LivreurRepositoryInterface):

    def create(self, db: Session, livreur: Livreur) -> Livreur:
        db.add(livreur)
        db.commit()
        db.refresh(livreur)

        return livreur

    def get_by_id(self, db: Session, livreur_id: int) -> Livreur | None:
        statement = select(Livreur).where(Livreur.id == livreur_id)

        return db.execute(statement).scalar_one_or_none()

    def get_all(self, db: Session) -> list[Livreur]:
        statement = select(Livreur).order_by(Livreur.id.desc())

        return list(db.execute(statement).scalars().all())

    def update(self, db: Session, livreur: Livreur) -> Livreur:
        db.commit()
        db.refresh(livreur)

        return livreur

    def delete(self, db: Session, livreur: Livreur) -> None:
        db.delete(livreur)
        db.commit()
