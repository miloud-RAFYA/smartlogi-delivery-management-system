from app.modules.zones.model import Zone
from app.modules.zones.schema import ZoneCreate, ZoneResponse, ZoneUpdate


def zone_create_to_model(data: ZoneCreate) -> Zone:
    return Zone(**data.model_dump())


def zone_to_response(zone: Zone) -> ZoneResponse:
    return ZoneResponse.model_validate(zone)


def update_zone_model(zone: Zone, data: ZoneUpdate) -> Zone:
    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(zone, field, value)

    return zone
