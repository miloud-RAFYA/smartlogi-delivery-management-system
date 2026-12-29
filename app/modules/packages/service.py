from sqlalchemy.orm import Session

from app.core.exceptions import (
    AlreadyExistsException,
    BusinessRuleException,
    NotFoundException,
)
from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.deliveries.interfaces import DeliveryRepositoryInterface
from app.modules.packages import mapper
from app.modules.packages.interfaces import PackageRepositoryInterface
from app.modules.packages.schema import PackageCreate, PackageResponse, PackageUpdate
from app.modules.recipients.interfaces import RecipientRepositoryInterface
from app.modules.zones.interfaces import ZoneRepositoryInterface


def _validate_relations(
    db: Session,
    data: dict[str, object],
    client_repository: ClientRepositoryInterface,
    recipient_repository: RecipientRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
    delivery_repository: DeliveryRepositoryInterface,
) -> None:

    # Validate the client.
    client_id = data.get("client_id")
    client = None

    if client_id is not None:
        if not isinstance(client_id, int):
            raise BusinessRuleException("client_id must be an integer.")

        client = client_repository.get_by_id(db, client_id)
        if client is None:
            raise NotFoundException("Client", client_id)

    # Validate the recipient.
    recipient_id = data.get("recipient_id")

    if recipient_id is not None:
        if not isinstance(recipient_id, int):
            raise BusinessRuleException("recipient_id must be an integer.")

        recipient = recipient_repository.get_by_id(db, recipient_id)
        if recipient is None:
            raise NotFoundException("Recipient", recipient_id)
        if client is not None and recipient.client_id != client.id:
            raise BusinessRuleException(
                "The recipient must belong to the package client."
            )

    # Validate the zone.
    zone_id = data.get("zone_id")

    if zone_id is not None:
        if not isinstance(zone_id, int):
            raise BusinessRuleException("zone_id must be an integer.")

        if zone_repository.get_by_id(db, zone_id) is None:
            raise NotFoundException("Zone", zone_id)

    # Validate the delivery.
    delivery_id = data.get("delivery_id")

    if delivery_id is not None:
        if not isinstance(delivery_id, int):
            raise BusinessRuleException("delivery_id must be an integer.")

        if delivery_repository.get_by_id(db, delivery_id) is None:
            raise NotFoundException("Delivery", delivery_id)


def create_package(
    db: Session,
    package_data: PackageCreate,
    package_repository: PackageRepositoryInterface,
    client_repository: ClientRepositoryInterface,
    recipient_repository: RecipientRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
    delivery_repository: DeliveryRepositoryInterface,
) -> PackageResponse:
    if (
        package_repository.get_by_tracking_number(db, package_data.tracking_number)
        is not None
    ):
        raise AlreadyExistsException("Package number")

    _validate_relations(
        db,
        package_data.model_dump(),
        client_repository,
        recipient_repository,
        zone_repository,
        delivery_repository,
    )
    package = mapper.package_create_to_model(package_data)
    created_package = package_repository.create(db, package)

    return mapper.package_to_response(created_package)


def get_package_by_id(
    db: Session,
    package_id: int,
    package_repository: PackageRepositoryInterface,
) -> PackageResponse:
    package = package_repository.get_by_id(db, package_id)
    if package is None:
        raise NotFoundException("Package", package_id)

    return mapper.package_to_response(package)


def get_packages(
    db: Session,
    package_repository: PackageRepositoryInterface,
) -> list[PackageResponse]:
    return [
        mapper.package_to_response(package)
        for package in package_repository.get_all(db)
    ]


def get_packages_by_client(
    db: Session,
    client_id: int,
    package_repository: PackageRepositoryInterface,
) -> list[PackageResponse]:
    return [
        mapper.package_to_response(package)
        for package in package_repository.get_by_client_id(db, client_id)
    ]


def get_packages_by_delivery(
    db: Session,
    delivery_id: int,
    package_repository: PackageRepositoryInterface,
) -> list[PackageResponse]:
    return [
        mapper.package_to_response(package)
        for package in package_repository.get_by_delivery_id(db, delivery_id)
    ]


def update_package(
    db: Session,
    package_id: int,
    package_data: PackageUpdate,
    package_repository: PackageRepositoryInterface,
    client_repository: ClientRepositoryInterface,
    recipient_repository: RecipientRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
    delivery_repository: DeliveryRepositoryInterface,
) -> PackageResponse:
    package = package_repository.get_by_id(db, package_id)
    if package is None:
        raise NotFoundException("Package", package_id)

    update_data = package_data.model_dump(exclude_unset=True)
    required_fields = {
        "tracking_number",
        "weight",
        "status",
        "priority",
        "destination_city",
        "client_id",
        "recipient_id",
        "zone_id",
    }
    for field in required_fields.intersection(update_data):
        if update_data[field] is None:
            raise BusinessRuleException(f"The field {field} cannot be null.")

    tracking_number = update_data.get("tracking_number")
    if tracking_number is not None:
        existing = package_repository.get_by_tracking_number(db, tracking_number)
        if existing is not None and existing.id != package.id:
            raise AlreadyExistsException("Package number")

    relation_data = {
        **update_data,
        "client_id": update_data.get("client_id", package.client_id),
        "recipient_id": update_data.get("recipient_id", package.recipient_id),
    }
    _validate_relations(
        db,
        relation_data,
        client_repository,
        recipient_repository,
        zone_repository,
        delivery_repository,
    )
    mapper.update_package_model(package, package_data)
    updated_package = package_repository.update(db, package)

    return mapper.package_to_response(updated_package)


def delete_package(
    db: Session,
    package_id: int,
    package_repository: PackageRepositoryInterface,
) -> bool:
    package = package_repository.get_by_id(db, package_id)
    if package is None:
        raise NotFoundException("Package", package_id)

    package_repository.delete(db, package)

    return True
