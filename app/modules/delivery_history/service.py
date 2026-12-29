from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.delivery_history import mapper
from app.modules.delivery_history.interfaces import DeliveryHistoryRepositoryInterface
from app.modules.delivery_history.schema import (
    DeliveryHistoryCreate,
    DeliveryHistoryResponse,
    DeliveryHistoryUpdate,
)
from app.modules.packages.interfaces import PackageRepositoryInterface


def create_delivery_history(
    db: Session,
    delivery_history_data: DeliveryHistoryCreate,
    delivery_history_repository: DeliveryHistoryRepositoryInterface,
    package_repository: PackageRepositoryInterface,
) -> DeliveryHistoryResponse:
    if package_repository.get_by_id(db, delivery_history_data.package_id) is None:
        raise NotFoundException("Package", delivery_history_data.package_id)

    delivery_history = mapper.delivery_history_create_to_model(delivery_history_data)
    created_delivery_history = delivery_history_repository.create(db, delivery_history)

    return mapper.delivery_history_to_response(created_delivery_history)


def get_delivery_history_by_id(
    db: Session,
    delivery_history_id: int,
    delivery_history_repository: DeliveryHistoryRepositoryInterface,
) -> DeliveryHistoryResponse:
    delivery_history = delivery_history_repository.get_by_id(db, delivery_history_id)
    if delivery_history is None:
        raise NotFoundException("DeliveryHistory", delivery_history_id)

    return mapper.delivery_history_to_response(delivery_history)


def get_delivery_history(
    db: Session,
    delivery_history_repository: DeliveryHistoryRepositoryInterface,
) -> list[DeliveryHistoryResponse]:
    return [
        mapper.delivery_history_to_response(delivery_history)
        for delivery_history in delivery_history_repository.get_all(db)
    ]


def get_delivery_history_by_client(
    db: Session,
    client_id: int,
    delivery_history_repository: DeliveryHistoryRepositoryInterface,
) -> list[DeliveryHistoryResponse]:
    return [
        mapper.delivery_history_to_response(record)
        for record in delivery_history_repository.get_by_client_id(db, client_id)
    ]


def get_delivery_history_by_delivery(
    db: Session,
    delivery_id: int,
    delivery_history_repository: DeliveryHistoryRepositoryInterface,
) -> list[DeliveryHistoryResponse]:
    return [
        mapper.delivery_history_to_response(record)
        for record in delivery_history_repository.get_by_delivery_id(db, delivery_id)
    ]


def get_delivery_history_by_package(
    db: Session,
    package_id: int,
    delivery_history_repository: DeliveryHistoryRepositoryInterface,
    package_repository: PackageRepositoryInterface,
) -> list[DeliveryHistoryResponse]:
    if package_repository.get_by_id(db, package_id) is None:
        raise NotFoundException("Package", package_id)

    return [
        mapper.delivery_history_to_response(delivery_history)
        for delivery_history in delivery_history_repository.get_by_package_id(
            db, package_id
        )
    ]


def update_delivery_history(
    db: Session,
    delivery_history_id: int,
    delivery_history_data: DeliveryHistoryUpdate,
    delivery_history_repository: DeliveryHistoryRepositoryInterface,
    package_repository: PackageRepositoryInterface,
) -> DeliveryHistoryResponse:
    delivery_history = delivery_history_repository.get_by_id(db, delivery_history_id)
    if delivery_history is None:
        raise NotFoundException("DeliveryHistory", delivery_history_id)

    update_data = delivery_history_data.model_dump(exclude_unset=True)
    if "status" in update_data and update_data["status"] is None:
        raise BusinessRuleException("The field status cannot be null.")
    if "package_id" in update_data:
        package_id = update_data["package_id"]
        if package_id is None:
            raise BusinessRuleException("The field package_id cannot be null.")
        if package_repository.get_by_id(db, package_id) is None:
            raise NotFoundException("Package", package_id)

    mapper.update_delivery_history_model(delivery_history, delivery_history_data)
    updated_delivery_history = delivery_history_repository.update(db, delivery_history)

    return mapper.delivery_history_to_response(updated_delivery_history)


def delete_delivery_history(
    db: Session,
    delivery_history_id: int,
    delivery_history_repository: DeliveryHistoryRepositoryInterface,
) -> bool:
    delivery_history = delivery_history_repository.get_by_id(db, delivery_history_id)
    if delivery_history is None:
        raise NotFoundException("DeliveryHistory", delivery_history_id)

    delivery_history_repository.delete(db, delivery_history)

    return True
