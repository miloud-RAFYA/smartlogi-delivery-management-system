from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.deliveries import mapper
from app.modules.deliveries.interfaces import DeliveryRepositoryInterface
from app.modules.deliveries.schema import (
    DeliveryCreate,
    DeliveryResponse,
    DeliveryUpdate,
)
from app.modules.zones.interfaces import ZoneRepositoryInterface


def create_delivery(
    db: Session,
    delivery_data: DeliveryCreate,
    delivery_repository: DeliveryRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
) -> DeliveryResponse:
    if zone_repository.get_by_id(db, delivery_data.zone_id) is None:
        raise NotFoundException("Zone", delivery_data.zone_id)

    delivery = mapper.delivery_create_to_model(delivery_data)
    created_delivery = delivery_repository.create(db, delivery)

    return mapper.delivery_to_response(created_delivery)


def get_delivery_by_id(
    db: Session,
    delivery_id: int,
    delivery_repository: DeliveryRepositoryInterface,
) -> DeliveryResponse:
    delivery = delivery_repository.get_by_id(db, delivery_id)

    if delivery is None:
        raise NotFoundException("Delivery", delivery_id)

    return mapper.delivery_to_response(delivery)


def get_deliveries(
    db: Session,
    delivery_repository: DeliveryRepositoryInterface,
) -> list[DeliveryResponse]:
    return [
        mapper.delivery_to_response(delivery)
        for delivery in delivery_repository.get_all(db)
    ]


def get_deliveries_by_client(
    db: Session,
    client_id: int,
    delivery_repository: DeliveryRepositoryInterface,
) -> list[DeliveryResponse]:
    return [
        mapper.delivery_to_response(delivery)
        for delivery in delivery_repository.get_by_client_id(db, client_id)
    ]


def delivery_is_assigned_to_client(
    db: Session,
    delivery_id: int,
    client_id: int,
    delivery_repository: DeliveryRepositoryInterface,
) -> bool:
    return delivery_repository.is_assigned_to_client(
        db,
        delivery_id,
        client_id,
    )


def update_delivery(
    db: Session,
    delivery_id: int,
    delivery_data: DeliveryUpdate,
    delivery_repository: DeliveryRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
) -> DeliveryResponse:
    delivery = delivery_repository.get_by_id(db, delivery_id)
    if delivery is None:
        raise NotFoundException("Delivery", delivery_id)

    update_data = delivery_data.model_dump(exclude_unset=True)
    required_fields = {
        "last_name",
        "first_name",
        "email",
        "vehicle",
        "zone_id",
        "is_active",
    }
    for field in required_fields.intersection(update_data):
        if update_data[field] is None:
            raise BusinessRuleException(f"The field {field} cannot be null.")

    zone_id = update_data.get("zone_id")
    if zone_id is not None and zone_repository.get_by_id(db, zone_id) is None:
        raise NotFoundException("Zone", zone_id)

    mapper.update_delivery_model(delivery, delivery_data)
    updated_delivery = delivery_repository.update(db, delivery)

    return mapper.delivery_to_response(updated_delivery)


def delete_delivery(
    db: Session,
    delivery_id: int,
    delivery_repository: DeliveryRepositoryInterface,
) -> bool:
    delivery = delivery_repository.get_by_id(db, delivery_id)
    if delivery is None:
        raise NotFoundException("Delivery", delivery_id)

    delivery_repository.delete(db, delivery)

    return True
