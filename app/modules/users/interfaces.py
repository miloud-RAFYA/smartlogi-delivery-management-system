from abc import ABC, abstractmethod

from app.modules.clients.model import Client
from app.modules.users.model import User


class UserRepositoryInterface(ABC):
    @abstractmethod
    def add(self, user: User) -> User:
        pass

    @abstractmethod
    def add_client_account(self, client: Client, user: User) -> User:
        pass

    @abstractmethod
    def get_by_id(self, user_id: int) -> User | None:
        pass

    @abstractmethod
    def get_by_email(self, email: str) -> User | None:
        pass

    @abstractmethod
    def get_all(self) -> list[User]:
        pass

    @abstractmethod
    def delete(self, user: User) -> None:
        pass

    @abstractmethod
    def client_exists(self, client_id: int) -> bool:
        pass

    @abstractmethod
    def delivery_exists(self, delivery_id: int) -> bool:
        pass

    @abstractmethod
    def manager_exists(self) -> bool:
        pass

    @abstractmethod
    def lock_manager_creation(self) -> None:
        pass
