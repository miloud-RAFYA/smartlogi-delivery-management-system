from app.modules.delivery_history.model import DeliveryHistory
from app.modules.delivery_history.schema import (
    DeliveryHistoryCreate,
    DeliveryHistoryResponse,
    DeliveryHistoryUpdate,
)


def delivery_history_create_to_model(data: DeliveryHistoryCreate) -> DeliveryHistory:
    return DeliveryHistory(**data.model_dump())


def delivery_history_to_response(
    delivery_history: DeliveryHistory,
) -> DeliveryHistoryResponse:
    return DeliveryHistoryResponse.model_validate(delivery_history)


def update_delivery_history_model(
    delivery_history: DeliveryHistory,
    data: DeliveryHistoryUpdate,
) -> DeliveryHistory:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(delivery_history, field, value)

    return delivery_history
