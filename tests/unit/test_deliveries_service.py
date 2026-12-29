from unittest.mock import Mock

import pytest

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.deliveries.interfaces import DeliveryRepositoryInterface
from app.modules.deliveries.schema import DeliveryCreate, DeliveryUpdate
from app.modules.deliveries.service import (
    create_delivery,
    delete_delivery,
    get_deliveries,
    get_delivery_by_id,
    update_delivery,
)
from app.modules.zones.interfaces import ZoneRepositoryInterface
from tests.helpers import make_delivery, make_zone


def test_create_delivery_requires_existing_zone() -> None:
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        create_delivery(
            Mock(),
            DeliveryCreate(
                last_name="Sam",
                first_name="Test",
                email="delivery@example.com",
                vehicle="Velo",
                zone_id=8,
            ),
            Mock(spec=DeliveryRepositoryInterface),
            zone_repository,
        )


def test_create_delivery_persists_with_valid_zone() -> None:
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = make_zone()
    repository = Mock(spec=DeliveryRepositoryInterface)
    repository.create.return_value = make_delivery()

    response = create_delivery(
        Mock(),
        DeliveryCreate(
            last_name="Sam",
            first_name="Test",
            email="delivery@example.com",
            vehicle="Velo",
            zone_id=1,
        ),
        repository,
        zone_repository,
    )

    assert response.zone_id == 1


def test_get_delivery_by_id_returns_response() -> None:
    repository = Mock(spec=DeliveryRepositoryInterface)
    repository.get_by_id.return_value = make_delivery()

    assert get_delivery_by_id(Mock(), 1, repository).id == 1


def test_get_deliveries_returns_repository_results() -> None:
    repository = Mock(spec=DeliveryRepositoryInterface)
    repository.get_all.return_value = [make_delivery()]

    assert [item.id for item in get_deliveries(Mock(), repository)] == [1]


def test_update_delivery_rejects_null_required_field() -> None:
    repository = Mock(spec=DeliveryRepositoryInterface)
    repository.get_by_id.return_value = make_delivery()

    with pytest.raises(BusinessRuleException):
        update_delivery(
            Mock(),
            1,
            DeliveryUpdate(zone_id=None),
            repository,
            Mock(spec=ZoneRepositoryInterface),
        )


def test_update_delivery_validates_and_persists_zone_change() -> None:
    repository = Mock(spec=DeliveryRepositoryInterface)
    delivery = make_delivery()
    repository.get_by_id.return_value = delivery
    repository.update.return_value = delivery
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = make_zone(zone_id=2)

    response = update_delivery(
        Mock(),
        1,
        DeliveryUpdate(zone_id=2),
        repository,
        zone_repository,
    )

    assert response.zone_id == 2
    repository.update.assert_called_once()


def test_update_delivery_rejects_missing_zone() -> None:
    repository = Mock(spec=DeliveryRepositoryInterface)
    repository.get_by_id.return_value = make_delivery()
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        update_delivery(
            Mock(),
            1,
            DeliveryUpdate(zone_id=99),
            repository,
            zone_repository,
        )


def test_delete_delivery_raises_when_missing() -> None:
    repository = Mock(spec=DeliveryRepositoryInterface)
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        delete_delivery(Mock(), 99, repository)


def test_delete_delivery_deletes_existing_record() -> None:
    repository = Mock(spec=DeliveryRepositoryInterface)
    repository.get_by_id.return_value = make_delivery()

    assert delete_delivery(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
