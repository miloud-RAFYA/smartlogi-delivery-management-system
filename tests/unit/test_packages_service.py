from decimal import Decimal
from unittest.mock import Mock

import pytest

from app.core.exceptions import (
    AlreadyExistsException,
    BusinessRuleException,
    NotFoundException,
)
from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.deliveries.interfaces import DeliveryRepositoryInterface
from app.modules.packages.interfaces import PackageRepositoryInterface
from app.modules.packages.schema import PackageCreate, PackageUpdate
from app.modules.packages.service import (
    create_package,
    delete_package,
    get_package_by_id,
    get_packages,
    update_package,
)
from app.modules.recipients.interfaces import RecipientRepositoryInterface
from app.modules.zones.interfaces import ZoneRepositoryInterface
from tests.helpers import make_client, make_package, make_recipient, make_zone


def _related_repositories() -> tuple[Mock, Mock, Mock, Mock]:
    client_repository = Mock(spec=ClientRepositoryInterface)
    client_repository.get_by_id.return_value = make_client()
    recipient_repository = Mock(spec=RecipientRepositoryInterface)
    recipient_repository.get_by_id.return_value = make_recipient()
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = make_zone()
    delivery_repository = Mock(spec=DeliveryRepositoryInterface)
    return (
        client_repository,
        recipient_repository,
        zone_repository,
        delivery_repository,
    )


def _create_data() -> PackageCreate:
    return PackageCreate(
        tracking_number="TRACK-1",
        weight=Decimal("2.50"),
        destination_city="Paris",
        client_id=1,
        recipient_id=1,
        zone_id=1,
    )


def test_create_package_validates_related_records() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_tracking_number.return_value = None
    client_repository, recipient_repository, zone_repository, delivery_repository = (
        _related_repositories()
    )
    client_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        create_package(
            Mock(),
            _create_data(),
            package_repository,
            client_repository,
            recipient_repository,
            zone_repository,
            delivery_repository,
        )

    package_repository.create.assert_not_called()


def test_create_package_rejects_duplicate_number() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_tracking_number.return_value = make_package()
    client_repository, recipient_repository, zone_repository, delivery_repository = (
        _related_repositories()
    )

    with pytest.raises(AlreadyExistsException):
        create_package(
            Mock(),
            _create_data(),
            package_repository,
            client_repository,
            recipient_repository,
            zone_repository,
            delivery_repository,
        )


def test_create_package_persists_valid_relations() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_tracking_number.return_value = None
    package_repository.create.return_value = make_package()
    client_repository, recipient_repository, zone_repository, delivery_repository = (
        _related_repositories()
    )

    response = create_package(
        Mock(),
        _create_data(),
        package_repository,
        client_repository,
        recipient_repository,
        zone_repository,
        delivery_repository,
    )

    assert response.tracking_number == "TRACK-1"
    client_repository.get_by_id.assert_called_once()
    recipient_repository.get_by_id.assert_called_once()
    zone_repository.get_by_id.assert_called_once()
    package_repository.create.assert_called_once()


def test_create_package_rejects_recipient_from_another_client() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_tracking_number.return_value = None
    (
        client_repository,
        recipient_repository,
        zone_repository,
        delivery_repository,
    ) = _related_repositories()
    recipient_repository.get_by_id.return_value = make_recipient(client_id=2)

    with pytest.raises(BusinessRuleException, match="recipient must belong"):
        create_package(
            Mock(),
            _create_data(),
            package_repository,
            client_repository,
            recipient_repository,
            zone_repository,
            delivery_repository,
        )

    package_repository.create.assert_not_called()


def test_get_package_by_id_returns_response() -> None:
    repository = Mock(spec=PackageRepositoryInterface)
    repository.get_by_id.return_value = make_package()

    assert get_package_by_id(Mock(), 1, repository).id == 1


def test_get_package_maps_repository_results() -> None:
    repository = Mock(spec=PackageRepositoryInterface)
    repository.get_all.return_value = [make_package()]

    assert [item.tracking_number for item in get_packages(Mock(), repository)] == [
        "TRACK-1"
    ]


def test_update_package_allows_unassigning_delivery() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_id.return_value = make_package(delivery_id=5)
    package_repository.update.side_effect = lambda _db, package: package
    client_repository, recipient_repository, zone_repository, delivery_repository = (
        _related_repositories()
    )

    response = update_package(
        Mock(),
        1,
        PackageUpdate(delivery_id=None),
        package_repository,
        client_repository,
        recipient_repository,
        zone_repository,
        delivery_repository,
    )

    assert response.delivery_id is None


def test_update_package_rejects_null_required_field() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_id.return_value = make_package()
    client_repository, recipient_repository, zone_repository, delivery_repository = (
        _related_repositories()
    )

    with pytest.raises(BusinessRuleException):
        update_package(
            Mock(),
            1,
            PackageUpdate(status=None),
            package_repository,
            client_repository,
            recipient_repository,
            zone_repository,
            delivery_repository,
        )


def test_update_package_rejects_duplicate_tracking_number() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_id.return_value = make_package()
    package_repository.get_by_tracking_number.return_value = make_package(
        package_id=2,
        tracking_number="TRACK-2",
    )
    client_repository, recipient_repository, zone_repository, delivery_repository = (
        _related_repositories()
    )

    with pytest.raises(AlreadyExistsException):
        update_package(
            Mock(),
            1,
            PackageUpdate(tracking_number="TRACK-2"),
            package_repository,
            client_repository,
            recipient_repository,
            zone_repository,
            delivery_repository,
        )


def test_delete_package_deletes_existing_record() -> None:
    repository = Mock(spec=PackageRepositoryInterface)
    repository.get_by_id.return_value = make_package()

    assert delete_package(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
