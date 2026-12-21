from unittest.mock import Mock

import pytest

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.livreurs.interfaces import LivreurRepositoryInterface
from app.modules.livreurs.schema import LivreurCreate, LivreurUpdate
from app.modules.livreurs.service import (
    create_livreur,
    delete_livreur,
    get_livreur_by_id,
    get_livreurs,
    update_livreur,
)
from app.modules.zones.interfaces import ZoneRepositoryInterface
from tests.helpers import make_livreur, make_zone


def test_create_livreur_requires_existing_zone() -> None:
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        create_livreur(
            Mock(),
            LivreurCreate(
                nom="Sam",
                prenom="Test",
                email="courier@example.com",
                vehicule="Velo",
                zone_id=8,
            ),
            Mock(spec=LivreurRepositoryInterface),
            zone_repository,
        )


def test_create_livreur_persists_with_valid_zone() -> None:
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = make_zone()
    repository = Mock(spec=LivreurRepositoryInterface)
    repository.create.return_value = make_livreur()

    response = create_livreur(
        Mock(),
        LivreurCreate(
            nom="Sam",
            prenom="Test",
            email="courier@example.com",
            vehicule="Velo",
            zone_id=1,
        ),
        repository,
        zone_repository,
    )

    assert response.zone_id == 1


def test_get_livreur_by_id_returns_response() -> None:
    repository = Mock(spec=LivreurRepositoryInterface)
    repository.get_by_id.return_value = make_livreur()

    assert get_livreur_by_id(Mock(), 1, repository).id == 1


def test_get_livreurs_returns_repository_results() -> None:
    repository = Mock(spec=LivreurRepositoryInterface)
    repository.get_all.return_value = [make_livreur()]

    assert [item.id for item in get_livreurs(Mock(), repository)] == [1]


def test_update_livreur_rejects_null_required_field() -> None:
    repository = Mock(spec=LivreurRepositoryInterface)
    repository.get_by_id.return_value = make_livreur()

    with pytest.raises(BusinessRuleException):
        update_livreur(
            Mock(),
            1,
            LivreurUpdate(zone_id=None),
            repository,
            Mock(spec=ZoneRepositoryInterface),
        )


def test_update_livreur_validates_and_persists_zone_change() -> None:
    repository = Mock(spec=LivreurRepositoryInterface)
    livreur = make_livreur()
    repository.get_by_id.return_value = livreur
    repository.update.return_value = livreur
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = make_zone(zone_id=2)

    response = update_livreur(
        Mock(),
        1,
        LivreurUpdate(zone_id=2),
        repository,
        zone_repository,
    )

    assert response.zone_id == 2
    repository.update.assert_called_once()


def test_update_livreur_rejects_missing_zone() -> None:
    repository = Mock(spec=LivreurRepositoryInterface)
    repository.get_by_id.return_value = make_livreur()
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        update_livreur(
            Mock(),
            1,
            LivreurUpdate(zone_id=99),
            repository,
            zone_repository,
        )


def test_delete_livreur_raises_when_missing() -> None:
    repository = Mock(spec=LivreurRepositoryInterface)
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        delete_livreur(Mock(), 99, repository)


def test_delete_livreur_deletes_existing_record() -> None:
    repository = Mock(spec=LivreurRepositoryInterface)
    repository.get_by_id.return_value = make_livreur()

    assert delete_livreur(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
