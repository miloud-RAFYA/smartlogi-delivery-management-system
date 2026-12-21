
from fastapi import APIRouter, status

from app.core.exceptions import (
    NotFoundException,
    BusinessRuleException,
)

from app.modules.clients import service
from app.modules.clients.dependencies import (
    DatabaseSession,
    ClientRepository,
)
from app.modules.clients.schema import (
    ClientCreate,
    ClientUpdate,
    ClientResponse,
)

router = APIRouter(
    prefix="/clients",
    tags=["Clients"],
)


# CREATE
@router.post(
    "/",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_client(
    client_data: ClientCreate,
    db: DatabaseSession,
    client_repository: ClientRepository,
):
    return service.create_client(
        db,
        client_data,
        client_repository,
    )


# GET ALL
@router.get("/", response_model=list[ClientResponse])
def get_clients(
    db: DatabaseSession,
    client_repository: ClientRepository,
):
    return service.get_clients(db, client_repository)


# GET BY ID
@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int,
    db: DatabaseSession,
    client_repository: ClientRepository,
):
    client = service.get_client_by_id(
        db,
        client_id,
        client_repository,
    )

    if client is None:
        raise NotFoundException("Client", client_id)

    return client


# UPDATE
@router.put("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    client_data: ClientUpdate,
    db: DatabaseSession,
    client_repository: ClientRepository,
):
    try:
        client = service.update_client(
            db,
            client_id,
            client_data,
            client_repository,
        )
    except ValueError as error:
        raise BusinessRuleException(str(error)) from error

    if client is None:
        raise NotFoundException("Client", client_id)

    return client


# DELETE
@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_client(
    client_id: int,
    db: DatabaseSession,
    client_repository: ClientRepository,
):
    deleted = service.delete_client(
        db,
        client_id,
        client_repository,
    )

    if not deleted:
        raise NotFoundException("Client", client_id)
