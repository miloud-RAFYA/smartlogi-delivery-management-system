from fastapi import APIRouter, status

from app.modules.zones import service
from app.modules.zones.dependencies import DatabaseSession, ZoneRepository
from app.modules.zones.schema import ZoneCreate, ZoneResponse, ZoneUpdate


router = APIRouter(
    prefix="/zones",
    tags=["Zones"],
)


@router.post(
    "/",
    response_model=ZoneResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_zone(
    zone_data: ZoneCreate,
    db: DatabaseSession,
    zone_repository: ZoneRepository,
) -> ZoneResponse:
    return service.create_zone(db, zone_data, zone_repository)


@router.get("/", response_model=list[ZoneResponse])
def get_zones(
    db: DatabaseSession,
    zone_repository: ZoneRepository,
) -> list[ZoneResponse]:
    return service.get_zones(db, zone_repository)


@router.get("/active", response_model=list[ZoneResponse])
def get_active_zones(
    db: DatabaseSession,
    zone_repository: ZoneRepository,
) -> list[ZoneResponse]:
    return service.get_active_zones(db, zone_repository)


@router.get("/code/{code}", response_model=ZoneResponse)
def get_zone_by_code(
    code: str,
    db: DatabaseSession,
    zone_repository: ZoneRepository,
) -> ZoneResponse:
    return service.get_zone_by_code(db, code, zone_repository)


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone_by_id(
    zone_id: int,
    db: DatabaseSession,
    zone_repository: ZoneRepository,
) -> ZoneResponse:
    return service.get_zone_by_id(db, zone_id, zone_repository)


@router.put("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    zone_data: ZoneUpdate,
    db: DatabaseSession,
    zone_repository: ZoneRepository,
) -> ZoneResponse:
    return service.update_zone(db, zone_id, zone_data, zone_repository)


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_zone(
    zone_id: int,
    db: DatabaseSession,
    zone_repository: ZoneRepository,
) -> None:
    service.delete_zone(db, zone_id, zone_repository)
