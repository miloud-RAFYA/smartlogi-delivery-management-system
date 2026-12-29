from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.clients.model import Client


class SqlAlchemyClientRepository(ClientRepositoryInterface):
    def create(self, db: Session, client: Client) -> Client:
        db.add(client)
        db.commit()
        db.refresh(client)
        return client

    def get_by_id(
        self,
        db: Session,
        client_id: int,
    ) -> Client | None:
        statement = select(Client).where(Client.id == client_id)
        return db.execute(statement).scalar_one_or_none()

    def get_all(self, db: Session) -> list[Client]:
        statement = select(Client).order_by(Client.id.desc())
        return list(db.execute(statement).scalars().all())

    def update(self, db: Session, client: Client) -> Client:
        db.commit()
        db.refresh(client)
        return client

    def delete(self, db: Session, client: Client) -> None:
        db.delete(client)
        db.commit()
