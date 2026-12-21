from unittest.mock import Mock

import pytest

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.colis.interfaces import ColisRepositoryInterface
from app.modules.historique.interfaces import HistoriqueRepositoryInterface
from app.modules.historique.schema import HistoriqueCreate, HistoriqueUpdate
from app.modules.historique.service import (
    create_historique,
    delete_historique,
    get_historique_by_id,
    get_historiques,
    get_historiques_by_colis,
    update_historique,
)
from tests.helpers import make_colis, make_historique


def test_create_historique_requires_existing_colis() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        create_historique(
            Mock(),
            HistoriqueCreate(colis_id=12, statut="en_transit"),
            Mock(spec=HistoriqueRepositoryInterface),
            colis_repository,
        )


def test_create_historique_returns_response() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_id.return_value = make_colis()
    repository = Mock(spec=HistoriqueRepositoryInterface)
    repository.create.return_value = make_historique()

    response = create_historique(
        Mock(),
        HistoriqueCreate(colis_id=1, statut="en_transit"),
        repository,
        colis_repository,
    )

    assert response.colis_id == 1


def test_get_historique_by_id_returns_response() -> None:
    repository = Mock(spec=HistoriqueRepositoryInterface)
    repository.get_by_id.return_value = make_historique()

    assert get_historique_by_id(Mock(), 1, repository).id == 1


def test_get_historiques_returns_repository_results() -> None:
    repository = Mock(spec=HistoriqueRepositoryInterface)
    repository.get_all.return_value = [make_historique()]

    assert [item.colis_id for item in get_historiques(Mock(), repository)] == [1]


def test_get_historiques_by_colis_checks_parent_exists() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        get_historiques_by_colis(
            Mock(),
            99,
            Mock(spec=HistoriqueRepositoryInterface),
            colis_repository,
        )


def test_get_historiques_by_colis_returns_matching_events() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_id.return_value = make_colis()
    repository = Mock(spec=HistoriqueRepositoryInterface)
    repository.get_by_colis_id.return_value = [make_historique()]

    result = get_historiques_by_colis(
        Mock(),
        1,
        repository,
        colis_repository,
    )

    assert [item.id for item in result] == [1]


def test_update_historique_rejects_null_status() -> None:
    repository = Mock(spec=HistoriqueRepositoryInterface)
    repository.get_by_id.return_value = make_historique()

    with pytest.raises(BusinessRuleException):
        update_historique(
            Mock(),
            1,
            HistoriqueUpdate(statut=None),
            repository,
            Mock(spec=ColisRepositoryInterface),
        )


def test_update_historique_persists_valid_status() -> None:
    repository = Mock(spec=HistoriqueRepositoryInterface)
    historique = make_historique()
    repository.get_by_id.return_value = historique
    repository.update.return_value = historique

    response = update_historique(
        Mock(),
        1,
        HistoriqueUpdate(statut="livre"),
        repository,
        Mock(spec=ColisRepositoryInterface),
    )

    assert response.statut == "livre"
    repository.update.assert_called_once()


def test_update_historique_requires_existing_new_colis() -> None:
    repository = Mock(spec=HistoriqueRepositoryInterface)
    repository.get_by_id.return_value = make_historique()
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        update_historique(
            Mock(),
            1,
            HistoriqueUpdate(colis_id=99),
            repository,
            colis_repository,
        )


def test_delete_historique_raises_when_missing() -> None:
    repository = Mock(spec=HistoriqueRepositoryInterface)
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        delete_historique(Mock(), 99, repository)


def test_delete_historique_deletes_existing_record() -> None:
    repository = Mock(spec=HistoriqueRepositoryInterface)
    repository.get_by_id.return_value = make_historique()

    assert delete_historique(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
