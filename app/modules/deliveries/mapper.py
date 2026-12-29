from app.modules.deliveries.model import Delivery
from app.modules.deliveries.schema import (
    DeliveryCreate,
    DeliveryResponse,
    DeliveryUpdate,
)


def delivery_create_to_model(data: DeliveryCreate) -> Delivery:
    return Delivery(**data.model_dump())


def delivery_to_response(delivery: Delivery) -> DeliveryResponse:
    return DeliveryResponse.model_validate(delivery)


def update_delivery_model(delivery: Delivery, data: DeliveryUpdate) -> Delivery:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(delivery, field, value)

    return delivery
