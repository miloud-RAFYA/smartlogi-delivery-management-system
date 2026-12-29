from app.modules.clients.model import Client
from app.modules.clients.schema import (
    ClientCreate,
    ClientResponse,
    ClientUpdate,
)


def client_create_to_model(data: ClientCreate) -> Client:
    """Convert creation data into a SQLAlchemy model."""
    return Client(**data.model_dump())


def client_to_response(client: Client) -> ClientResponse:
    """Convert a SQLAlchemy model into a response schema."""
    return ClientResponse.model_validate(client)


def update_client_model(
    client: Client,
    data: ClientUpdate,
) -> Client:
    """Apply update data to the Client model."""
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(client, field, value)

    return client
