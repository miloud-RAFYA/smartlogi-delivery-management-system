from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.modules.clients.model import Client
from app.modules.deliveries.model import Delivery
from app.modules.users.interfaces import UserRepositoryInterface
from app.modules.users.model import User, UserRole

_MANAGER_CREATION_LOCK_KEY = 731_905_117


class UserRepository(UserRepositoryInterface):
    def __init__(self, session: Session):
        self.session = session

    def add(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()
        self.session.refresh(user)

        return user

    def add_client_account(self, client: Client, user: User) -> User:
        self.session.add(client)
        self.session.flush()
        user.client_id = client.id
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)

        return user

    def get_by_id(self, user_id: int) -> User | None:
        statement = select(User).where(User.id == user_id)

        return self.session.scalar(statement)

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email.lower())

        return self.session.scalar(statement)

    def get_all(self) -> list[User]:
        statement = select(User).order_by(User.id)

        return list(self.session.scalars(statement).all())

    def delete(self, user: User) -> None:
        self.session.delete(user)
        self.session.flush()

    def client_exists(self, client_id: int) -> bool:
        statement = select(Client.id).where(Client.id == client_id)

        return self.session.scalar(statement) is not None

    def delivery_exists(self, delivery_id: int) -> bool:
        statement = select(Delivery.id).where(Delivery.id == delivery_id)

        return self.session.scalar(statement) is not None

    def manager_exists(self) -> bool:
        statement = (
            select(User.id)
            .where(User.role == UserRole.MANAGER)
            .limit(1)
        )

        return self.session.scalar(statement) is not None

    def lock_manager_creation(self) -> None:
        self.session.execute(
            text("SELECT pg_advisory_xact_lock(:lock_key)"),
            {"lock_key": _MANAGER_CREATION_LOCK_KEY},
        )
