from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessRuleException,
    NotFoundException,
)
from app.modules.clients.interfaces import (
    ClientRepositoryInterface,
)
from app.modules.recipients.interfaces import (
    RecipientRepositoryInterface,
)
from app.modules.recipients.mapper import (
    recipient_create_to_model,
    recipient_to_response,
    update_recipient_model,
)
from app.modules.recipients.schema import (
    RecipientCreate,
    RecipientResponse,
    RecipientUpdate,
)


def create_recipient(
    db: Session,
    recipient_data: RecipientCreate,
    recipient_repository: RecipientRepositoryInterface,
    client_repository: ClientRepositoryInterface,
) -> RecipientResponse:

    # 1. Verify that the client exists.
    client = client_repository.get_by_id(
        db,
        recipient_data.client_id,
    )

    if client is None:
        raise NotFoundException(
            "Client",
            recipient_data.client_id,
        )

    # 2. Conversion Schema -> Model
    new_recipient = recipient_create_to_model(recipient_data)

    # 3. Save the recipient in the database.
    created_recipient = recipient_repository.create(
        db,
        new_recipient,
    )

    # 4. Conversion Model -> Response Schema
    return recipient_to_response(created_recipient)


def get_recipient_by_id(
    db: Session,
    recipient_id: int,
    recipient_repository: RecipientRepositoryInterface,
) -> RecipientResponse | None:

    recipient = recipient_repository.get_by_id(
        db,
        recipient_id,
    )

    if recipient is None:
        return None

    return recipient_to_response(recipient)


def recipient_is_assigned_to_delivery(
    db: Session,
    recipient_id: int,
    delivery_id: int,
    recipient_repository: RecipientRepositoryInterface,
) -> bool:
    return recipient_repository.is_assigned_to_delivery(
        db,
        recipient_id,
        delivery_id,
    )


def get_recipients(
    db: Session,
    recipient_repository: RecipientRepositoryInterface,
) -> list[RecipientResponse]:

    recipients = recipient_repository.get_all(db)

    return [recipient_to_response(recipient) for recipient in recipients]


def get_recipients_by_client(
    db: Session,
    client_id: int,
    recipient_repository: RecipientRepositoryInterface,
    client_repository: ClientRepositoryInterface,
) -> list[RecipientResponse]:

    # Verify that the client exists.
    client = client_repository.get_by_id(db, client_id)

    if client is None:
        raise NotFoundException("Client", client_id)

    recipients = recipient_repository.get_by_client_id(
        db,
        client_id,
    )

    return [recipient_to_response(recipient) for recipient in recipients]


def update_recipient(
    db: Session,
    recipient_id: int,
    recipient_data: RecipientUpdate,
    recipient_repository: RecipientRepositoryInterface,
    client_repository: ClientRepositoryInterface,
) -> RecipientResponse | None:

    # 1. Retrieve the recipient.
    recipient = recipient_repository.get_by_id(
        db,
        recipient_id,
    )

    if recipient is None:
        return None

    # 2. Retrieve only the fields explicitly sent.
    update_data = recipient_data.model_dump(exclude_unset=True)

    # 3. Validate null values.
    for field, value in update_data.items():
        if value is None:
            raise BusinessRuleException(f"The field {field} cannot be null.")

    # 4. Validate the new client if client_id changed.
    if "client_id" in update_data:
        client = client_repository.get_by_id(
            db,
            update_data["client_id"],
        )

        if client is None:
            raise NotFoundException(
                "Client",
                update_data["client_id"],
            )

    # 5. Update the model with the mapper.
    update_recipient_model(
        recipient,
        recipient_data,
    )

    # 6. Save the changes.
    updated_recipient = recipient_repository.update(
        db,
        recipient,
    )

    # 7. Conversion Model -> Response Schema
    return recipient_to_response(updated_recipient)


def delete_recipient(
    db: Session,
    recipient_id: int,
    recipient_repository: RecipientRepositoryInterface,
) -> bool:

    # 1. Retrieve the recipient.
    recipient = recipient_repository.get_by_id(
        db,
        recipient_id,
    )

    if recipient is None:
        return False

    # 2. Delete the recipient.
    recipient_repository.delete(
        db,
        recipient,
    )

    return True
