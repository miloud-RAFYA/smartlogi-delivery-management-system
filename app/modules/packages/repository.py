from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.packages.interfaces import PackageRepositoryInterface
from app.modules.packages.model import Package


class SqlAlchemyPackageRepository(PackageRepositoryInterface):
    def create(self, db: Session, package: Package) -> Package:
        db.add(package)
        db.commit()
        db.refresh(package)

        return package

    def get_by_id(self, db: Session, package_id: int) -> Package | None:
        statement = select(Package).where(Package.id == package_id)

        return db.execute(statement).scalar_one_or_none()

    def get_by_tracking_number(
        self, db: Session, tracking_number: str
    ) -> Package | None:
        statement = select(Package).where(Package.tracking_number == tracking_number)

        return db.execute(statement).scalar_one_or_none()

    def get_all(self, db: Session) -> list[Package]:
        statement = select(Package).order_by(Package.id.desc())

        return list(db.execute(statement).scalars().all())

    def get_by_client_id(self, db: Session, client_id: int) -> list[Package]:
        statement = (
            select(Package)
            .where(Package.client_id == client_id)
            .order_by(Package.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def get_by_delivery_id(self, db: Session, delivery_id: int) -> list[Package]:
        statement = (
            select(Package)
            .where(Package.delivery_id == delivery_id)
            .order_by(Package.id.desc())
        )

        return list(db.execute(statement).scalars().all())

    def update(self, db: Session, package: Package) -> Package:
        db.commit()
        db.refresh(package)

        return package

    def delete(self, db: Session, package: Package) -> None:
        db.delete(package)
        db.commit()
