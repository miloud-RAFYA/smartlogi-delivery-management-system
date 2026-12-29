from app.modules.recipients.model import Recipient
from app.modules.recipients.schema import (
    RecipientCreate,
    RecipientResponse,
    RecipientUpdate,
)


def recipient_create_to_model(
    data: RecipientCreate,
) -> Recipient:
    return Recipient(**data.model_dump())


def recipient_to_response(
    recipient: Recipient,
) -> RecipientResponse:
    return RecipientResponse.model_validate(recipient)


def update_recipient_model(
    recipient: Recipient,
    data: RecipientUpdate,
) -> Recipient:

    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(recipient, field, value)

    return recipient
