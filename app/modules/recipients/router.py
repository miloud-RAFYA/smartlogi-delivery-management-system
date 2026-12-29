
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from app.modules.clients.dependencies import ClientRepository
from app.modules.recipients import service
from app.modules.recipients.dependencies import (
    DatabaseSession,
    RecipientRepository,
)
from app.modules.recipients.schema import (
    RecipientCreate,
    RecipientResponse,
    RecipientUpdate,
)
from app.modules.users.dependencies import (
    get_current_user,
    require_role,
)
from app.modules.users.model import User, UserRole

router = APIRouter(
    prefix="/recipients",
    tags=["Recipients"],
)


# CREATE RECIPIENT - MANAGER ONLY
@router.post(
    "/",
    response_model=RecipientResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(require_role(UserRole.MANAGER)),
    ],
)
def create_recipient(
    data: RecipientCreate,
    db: DatabaseSession,
    recipient_repository: RecipientRepository,
    client_repository: ClientRepository,
):
    return service.create_recipient(
        db,
        data,
        recipient_repository,
        client_repository,
    )


# GET ALL RECIPIENTS - MANAGER ONLY
@router.get(
    "/",
    response_model=list[RecipientResponse],
    dependencies=[
        Depends(require_role(UserRole.MANAGER)),
    ],
)
def get_recipients(
    db: DatabaseSession,
    recipient_repository: RecipientRepository,
):
    return service.get_recipients(
        db,
        recipient_repository,
    )


# GET RECIPIENT BY ID - MANAGER OR OWNER CLIENT
@router.get(
    "/{recipient_id}",
    response_model=RecipientResponse,
)
def get_recipient_by_id(
    recipient_id: int,
    db: DatabaseSession,
    recipient_repository: RecipientRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
):
    recipient = service.get_recipient_by_id(
        db,
        recipient_id,
        recipient_repository,
    )

    if recipient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found",
        )

    if current_user.role == UserRole.CLIENT:
        if current_user.client_id != recipient.client_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot access another client's recipient.",
            )

    elif current_user.role == UserRole.DELIVERY:
        if current_user.delivery_id is None or not service.recipient_is_assigned_to_delivery(
            db,
            recipient_id,
            current_user.delivery_id,
            recipient_repository,
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot access an unassigned recipient.",
            )

    elif current_user.role != UserRole.MANAGER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access this recipient.",
        )

    return recipient


# GET RECIPIENTS BY CLIENT ID - MANAGER OR OWNER CLIENT
@router.get(
    "/client/{client_id}",
    response_model=list[RecipientResponse],
)
def get_recipients_by_client(
    client_id: int,
    db: DatabaseSession,
    recipient_repository: RecipientRepository,
    client_repository: ClientRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
):
    if current_user.role == UserRole.CLIENT:
        if current_user.client_id != client_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot access another client's recipients.",
            )

    elif current_user.role != UserRole.MANAGER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to access these recipients.",
        )

    return service.get_recipients_by_client(
        db,
        client_id,
        recipient_repository,
        client_repository,
    )


# UPDATE RECIPIENT - MANAGER OR OWNER CLIENT
@router.put(
    "/{recipient_id}",
    response_model=RecipientResponse,
)
def update_recipient(
    recipient_id: int,
    data: RecipientUpdate,
    db: DatabaseSession,
    recipient_repository: RecipientRepository,
    client_repository: ClientRepository,
    current_user: User = Depends(get_current_user),  # noqa: B008
):
    recipient = service.get_recipient_by_id(
        db,
        recipient_id,
        recipient_repository,
    )

    if recipient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found",
        )

    # Check CLIENT ownership
    if current_user.role == UserRole.CLIENT:
        if current_user.client_id != recipient.client_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot modify another client's recipient.",
            )

        if (
            "client_id" in data.model_fields_set
            and data.client_id != current_user.client_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot transfer a recipient to another client.",
            )

    elif current_user.role != UserRole.MANAGER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify recipients.",
        )

    updated_recipient = service.update_recipient(
        db,
        recipient_id,
        data,
        recipient_repository,
        client_repository,
    )

    if updated_recipient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found",
        )

    return updated_recipient


# DELETE RECIPIENT - MANAGER ONLY
@router.delete(
    "/{recipient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(require_role(UserRole.MANAGER)),
    ],
)
def delete_recipient(
    recipient_id: int,
    db: DatabaseSession,
    recipient_repository: RecipientRepository,
):
    deleted = service.delete_recipient(
        db,
        recipient_id,
        recipient_repository,
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found",
        )
