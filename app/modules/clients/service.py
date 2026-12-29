from sqlalchemy.orm import Session

from app.modules.clients import mapper
from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.clients.model import Client
from app.modules.clients.schema import ClientCreate, ClientUpdate


def create_client(
    db: Session,
    client_data: ClientCreate,
    client_repository: ClientRepositoryInterface,
) -> Client:

    new_client = mapper.client_create_to_model(client_data)

    return client_repository.create(db, new_client)


def get_client_by_id(
    db: Session,
    client_id: int,
    client_repository: ClientRepositoryInterface,
) -> Client | None:

    return client_repository.get_by_id(db, client_id)


def get_clients(
    db: Session,
    client_repository: ClientRepositoryInterface,
) -> list[Client]:

    return client_repository.get_all(db)


def update_client(
    db: Session,
    client_id: int,
    client_data: ClientUpdate,
    client_repository: ClientRepositoryInterface,
) -> Client | None:

    client = client_repository.get_by_id(db, client_id)

    if client is None:
        return None

    update_data = client_data.model_dump(exclude_unset=True)

    required_fields = {"last_name", "first_name", "phone"}

    for field, value in update_data.items():
        if field in required_fields and value is None:
            raise ValueError(f"The field {field} cannot be empty.")

    mapper.update_client_model(client, client_data)

    return client_repository.update(db, client)


def delete_client(
    db: Session,
    client_id: int,
    client_repository: ClientRepositoryInterface,
) -> bool:

    client = client_repository.get_by_id(db, client_id)

    if client is None:
        return False

    client_repository.delete(db, client)

    return True
