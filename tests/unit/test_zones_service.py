from unittest.mock import Mock

import pytest

from app.core.exceptions import (
    AlreadyExistsException,
    BusinessRuleException,
    NotFoundException,
)
from app.modules.zones.interfaces import ZoneRepositoryInterface
from app.modules.zones.schema import ZoneCreate, ZoneUpdate
from app.modules.zones.service import (
    create_zone,
    delete_zone,
    get_active_zones,
    get_zone_by_code,
    get_zone_by_id,
    get_zones,
    update_zone,
)
from tests.helpers import make_zone


def test_create_zone_rejects_duplicate_code() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    repository.get_by_code.return_value = make_zone()

    with pytest.raises(AlreadyExistsException):
        create_zone(
            Mock(),
            ZoneCreate(name="Central", code="ZONE-1", city="Paris"),
            repository,
        )

    repository.create.assert_not_called()


def test_create_zone_persists_new_zone() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    repository.get_by_code.return_value = None
    repository.create.return_value = make_zone()

    response = create_zone(
        Mock(),
        ZoneCreate(name="Central", code="ZONE-1", city="Paris"),
        repository,
    )

    assert response.code == "ZONE-1"
    repository.create.assert_called_once()


def test_get_zone_by_id_returns_response() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    repository.get_by_id.return_value = make_zone()

    assert get_zone_by_id(Mock(), 1, repository).id == 1


def test_get_zone_by_code_raises_for_missing_zone() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    repository.get_by_code.return_value = None

    with pytest.raises(NotFoundException):
        get_zone_by_code(Mock(), "UNKNOWN", repository)


def test_get_active_zones_maps_repository_results() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    repository.get_all_active.return_value = [make_zone()]

    zones = get_active_zones(Mock(), repository)

    assert [zone.code for zone in zones] == ["ZONE-1"]


def test_get_zones_maps_repository_results() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    repository.get_all.return_value = [make_zone()]

    assert [zone.code for zone in get_zones(Mock(), repository)] == ["ZONE-1"]


def test_update_zone_rejects_null_required_field() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    repository.get_by_id.return_value = make_zone()

    with pytest.raises(BusinessRuleException):
        update_zone(Mock(), 1, ZoneUpdate(city=None), repository)

    repository.update.assert_not_called()


def test_update_zone_persists_valid_changes() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    zone = make_zone()
    repository.get_by_id.return_value = zone
    repository.update.return_value = zone

    response = update_zone(
        Mock(),
        1,
        ZoneUpdate(name="West"),
        repository,
    )

    assert response.name == "West"
    repository.update.assert_called_once()


def test_delete_zone_deletes_existing_zone() -> None:
    repository = Mock(spec=ZoneRepositoryInterface)
    repository.get_by_id.return_value = make_zone()

    assert delete_zone(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
