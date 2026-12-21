from app.modules.clients.model import Client
from app.modules.clients.schema import (
    ClientCreate,
    ClientUpdate,
    ClientResponse,
)


def client_create_to_model(data: ClientCreate) -> Client:
    """Convertir les données de création en modèle SQLAlchemy."""
    return Client(**data.model_dump())


def client_to_response(client: Client) -> ClientResponse:
    """Convertir un modèle SQLAlchemy en schéma de réponse."""
    return ClientResponse.model_validate(client)


def update_client_model(
    client: Client,
    data: ClientUpdate,
) -> Client:
    """Appliquer les modifications au modèle Client."""
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(client, field, value)

    return client
