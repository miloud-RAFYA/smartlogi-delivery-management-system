
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.exceptions import (
    BusinessRuleException,
    NotFoundException,
)
from app.modules.clients import service
from app.modules.clients.dependencies import (
    ClientRepository,
    DatabaseSession,
)
from app.modules.clients.schema import (
    ClientCreate,
    ClientResponse,
    ClientUpdate,
)
from app.modules.users.dependencies import require_role
from app.modules.users.model import User, UserRole

router = APIRouter(
    prefix="/clients",
    tags=["Clients"],
)


# CREATE — MANAGER only
@router.post(
    "/",
    response_model=ClientResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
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


# GET ALL — MANAGER only
@router.get(
    "/",
    response_model=list[ClientResponse],
    dependencies=[Depends(require_role(UserRole.MANAGER))],
)
def get_clients(
    db: DatabaseSession,
    client_repository: ClientRepository,
):
    return service.get_clients(db, client_repository)


# GET BY ID — MANAGER or CLIENT (own record)
@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int,
    db: DatabaseSession,
    client_repository: ClientRepository,
    current_user: User = Depends(  # noqa: B008
        require_role(UserRole.MANAGER, UserRole.CLIENT),  # noqa: B008
    ),
):
    client = service.get_client_by_id(
        db,
        client_id,
        client_repository,
    )

    if client is None:
        raise NotFoundException("Client", client_id)

    if (
        current_user.role == UserRole.CLIENT
        and current_user.client_id != client_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access another client's information.",
        )

    return client


# UPDATE — MANAGER or CLIENT (own record)
@router.put("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    client_data: ClientUpdate,
    db: DatabaseSession,
    client_repository: ClientRepository,
    current_user: User = Depends(  # noqa: B008
        require_role(UserRole.MANAGER, UserRole.CLIENT),  # noqa: B008
    ),
):
    client = service.get_client_by_id(
        db,
        client_id,
        client_repository,
    )

    if client is None:
        raise NotFoundException("Client", client_id)

    if (
        current_user.role == UserRole.CLIENT
        and current_user.client_id != client_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update another client's information.",
        )

    try:
        updated_client = service.update_client(
            db,
            client_id,
            client_data,
            client_repository,
        )
    except ValueError as error:
        raise BusinessRuleException(str(error)) from error

    return updated_client


# DELETE — MANAGER only
@router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_role(UserRole.MANAGER))],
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
