from unittest.mock import Mock

import pytest

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.delivery_history.interfaces import DeliveryHistoryRepositoryInterface
from app.modules.delivery_history.schema import (
    DeliveryHistoryCreate,
    DeliveryHistoryUpdate,
)
from app.modules.delivery_history.service import (
    create_delivery_history,
    delete_delivery_history,
    get_delivery_history,
    get_delivery_history_by_id,
    get_delivery_history_by_package,
    update_delivery_history,
)
from app.modules.packages.interfaces import PackageRepositoryInterface
from tests.helpers import make_delivery_history, make_package


def test_create_delivery_history_requires_existing_package() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        create_delivery_history(
            Mock(),
            DeliveryHistoryCreate(package_id=12, status="in_transit"),
            Mock(spec=DeliveryHistoryRepositoryInterface),
            package_repository,
        )


def test_create_delivery_history_returns_response() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_id.return_value = make_package()
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    repository.create.return_value = make_delivery_history()

    response = create_delivery_history(
        Mock(),
        DeliveryHistoryCreate(package_id=1, status="in_transit"),
        repository,
        package_repository,
    )

    assert response.package_id == 1


def test_get_delivery_history_by_id_returns_response() -> None:
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    repository.get_by_id.return_value = make_delivery_history()

    assert get_delivery_history_by_id(Mock(), 1, repository).id == 1


def test_get_delivery_history_returns_repository_results() -> None:
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    repository.get_all.return_value = [make_delivery_history()]

    assert [item.package_id for item in get_delivery_history(Mock(), repository)] == [1]


def test_get_delivery_history_by_package_checks_parent_exists() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        get_delivery_history_by_package(
            Mock(),
            99,
            Mock(spec=DeliveryHistoryRepositoryInterface),
            package_repository,
        )


def test_get_delivery_history_by_package_returns_matching_events() -> None:
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_id.return_value = make_package()
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    repository.get_by_package_id.return_value = [make_delivery_history()]

    result = get_delivery_history_by_package(
        Mock(),
        1,
        repository,
        package_repository,
    )

    assert [item.id for item in result] == [1]


def test_update_delivery_history_rejects_null_status() -> None:
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    repository.get_by_id.return_value = make_delivery_history()

    with pytest.raises(BusinessRuleException):
        update_delivery_history(
            Mock(),
            1,
            DeliveryHistoryUpdate(status=None),
            repository,
            Mock(spec=PackageRepositoryInterface),
        )


def test_update_delivery_history_persists_valid_status() -> None:
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    delivery_history = make_delivery_history()
    repository.get_by_id.return_value = delivery_history
    repository.update.return_value = delivery_history

    response = update_delivery_history(
        Mock(),
        1,
        DeliveryHistoryUpdate(status="delivered"),
        repository,
        Mock(spec=PackageRepositoryInterface),
    )

    assert response.status == "delivered"
    repository.update.assert_called_once()


def test_update_delivery_history_requires_existing_new_package() -> None:
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    repository.get_by_id.return_value = make_delivery_history()
    package_repository = Mock(spec=PackageRepositoryInterface)
    package_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        update_delivery_history(
            Mock(),
            1,
            DeliveryHistoryUpdate(package_id=99),
            repository,
            package_repository,
        )


def test_delete_delivery_history_raises_when_missing() -> None:
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        delete_delivery_history(Mock(), 99, repository)


def test_delete_delivery_history_deletes_existing_record() -> None:
    repository = Mock(spec=DeliveryHistoryRepositoryInterface)
    repository.get_by_id.return_value = make_delivery_history()

    assert delete_delivery_history(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
