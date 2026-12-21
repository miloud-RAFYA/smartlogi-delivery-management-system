from sqlalchemy.orm import Session

from app.core.exceptions import (
    AlreadyExistsException,
    BusinessRuleException,
    NotFoundException,
)
from app.modules.zones import mapper
from app.modules.zones.interfaces import ZoneRepositoryInterface
from app.modules.zones.schema import ZoneCreate, ZoneResponse, ZoneUpdate


def create_zone(
    db: Session,
    zone_data: ZoneCreate,
    zone_repository: ZoneRepositoryInterface,
) -> ZoneResponse:
    if zone_repository.get_by_code(db, zone_data.code) is not None:
        raise AlreadyExistsException("Zone code")

    new_zone = mapper.zone_create_to_model(zone_data)
    created_zone = zone_repository.create(db, new_zone)

    return mapper.zone_to_response(created_zone)


def get_zone_by_id(
    db: Session,
    zone_id: int,
    zone_repository: ZoneRepositoryInterface,
) -> ZoneResponse:
    zone = zone_repository.get_by_id(db, zone_id)

    if zone is None:
        raise NotFoundException("Zone", zone_id)

    return mapper.zone_to_response(zone)


def get_zone_by_code(
    db: Session,
    code: str,
    zone_repository: ZoneRepositoryInterface,
) -> ZoneResponse:
    zone = zone_repository.get_by_code(db, code)

    if zone is None:
        raise NotFoundException("Zone", code)

    return mapper.zone_to_response(zone)


def get_zones(
    db: Session,
    zone_repository: ZoneRepositoryInterface,
) -> list[ZoneResponse]:
    zones = zone_repository.get_all(db)

    return [mapper.zone_to_response(zone) for zone in zones]


def get_active_zones(
    db: Session,
    zone_repository: ZoneRepositoryInterface,
) -> list[ZoneResponse]:
    zones = zone_repository.get_all_active(db)

    return [mapper.zone_to_response(zone) for zone in zones]


def update_zone(
    db: Session,
    zone_id: int,
    zone_data: ZoneUpdate,
    zone_repository: ZoneRepositoryInterface,
) -> ZoneResponse:
    zone = zone_repository.get_by_id(db, zone_id)

    if zone is None:
        raise NotFoundException("Zone", zone_id)

    update_data = zone_data.model_dump(exclude_unset=True)
    required_fields = {"nom", "code", "ville", "is_active"}

    for field in required_fields.intersection(update_data):
        if update_data[field] is None:
            raise BusinessRuleException(
                f"Le champ {field} ne peut pas être null."
            )

    new_code = update_data.get("code")
    if new_code is not None:
        existing_zone = zone_repository.get_by_code(db, new_code)
        if existing_zone is not None and existing_zone.id != zone.id:
            raise AlreadyExistsException("Zone code")

    mapper.update_zone_model(zone, zone_data)
    updated_zone = zone_repository.update(db, zone)

    return mapper.zone_to_response(updated_zone)


def delete_zone(
    db: Session,
    zone_id: int,
    zone_repository: ZoneRepositoryInterface,
) -> bool:
    zone = zone_repository.get_by_id(db, zone_id)

    if zone is None:
        raise NotFoundException("Zone", zone_id)

    zone_repository.delete(db, zone)

    return True
