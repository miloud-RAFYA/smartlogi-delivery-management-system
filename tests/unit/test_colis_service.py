from unittest.mock import Mock
from decimal import Decimal
import pytest

from app.core.exceptions import (
    AlreadyExistsException,
    BusinessRuleException,
    NotFoundException,
)
from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.colis.interfaces import ColisRepositoryInterface
from app.modules.colis.schema import ColisCreate, ColisUpdate
from app.modules.colis.service import (
    create_colis,
    delete_colis,
    delete_colis,
    get_colis,
    get_colis_by_id,
    update_colis,
)
from app.modules.destinataires.interfaces import DestinataireRepositoryInterface
from app.modules.livreurs.interfaces import LivreurRepositoryInterface
from app.modules.zones.interfaces import ZoneRepositoryInterface
from tests.helpers import make_client, make_colis, make_destinataire, make_zone


def _related_repositories() -> tuple[Mock, Mock, Mock, Mock]:
    client_repository = Mock(spec=ClientRepositoryInterface)
    client_repository.get_by_id.return_value = make_client()
    destinataire_repository = Mock(spec=DestinataireRepositoryInterface)
    destinataire_repository.get_by_id.return_value = make_destinataire()
    zone_repository = Mock(spec=ZoneRepositoryInterface)
    zone_repository.get_by_id.return_value = make_zone()
    livreur_repository = Mock(spec=LivreurRepositoryInterface)
    return (
        client_repository,
        destinataire_repository,
        zone_repository,
        livreur_repository,
    )


def _create_data() -> ColisCreate:
    return ColisCreate(
        numero="TRACK-1",
        poids=Decimal("2.50"),
        ville_destination="Paris",
        client_id=1,
        destinataire_id=1,
        zone_id=1,
    )


def test_create_colis_validates_related_records() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_numero.return_value = None
    client_repository, destinataire_repository, zone_repository, livreur_repository = (
        _related_repositories()
    )
    client_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        create_colis(
            Mock(),
            _create_data(),
            colis_repository,
            client_repository,
            destinataire_repository,
            zone_repository,
            livreur_repository,
        )

    colis_repository.create.assert_not_called()


def test_create_colis_rejects_duplicate_number() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_numero.return_value = make_colis()
    client_repository, destinataire_repository, zone_repository, livreur_repository = (
        _related_repositories()
    )

    with pytest.raises(AlreadyExistsException):
        create_colis(
            Mock(),
            _create_data(),
            colis_repository,
            client_repository,
            destinataire_repository,
            zone_repository,
            livreur_repository,
        )


def test_create_colis_persists_valid_relations() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_numero.return_value = None
    colis_repository.create.return_value = make_colis()
    client_repository, destinataire_repository, zone_repository, livreur_repository = (
        _related_repositories()
    )

    response = create_colis(
        Mock(),
        _create_data(),
        colis_repository,
        client_repository,
        destinataire_repository,
        zone_repository,
        livreur_repository,
    )

    assert response.numero == "TRACK-1"
    client_repository.get_by_id.assert_called_once()
    destinataire_repository.get_by_id.assert_called_once()
    zone_repository.get_by_id.assert_called_once()
    colis_repository.create.assert_called_once()


def test_get_colis_by_id_returns_response() -> None:
    repository = Mock(spec=ColisRepositoryInterface)
    repository.get_by_id.return_value = make_colis()

    assert get_colis_by_id(Mock(), 1, repository).id == 1


def test_get_colis_maps_repository_results() -> None:
    repository = Mock(spec=ColisRepositoryInterface)
    repository.get_all.return_value = [make_colis()]

    assert [item.numero for item in get_colis(Mock(), repository)] == ["TRACK-1"]


def test_update_colis_allows_unassigning_courier() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_id.return_value = make_colis(livreur_id=5)
    colis_repository.update.side_effect = lambda _db, colis: colis
    client_repository, destinataire_repository, zone_repository, livreur_repository = (
        _related_repositories()
    )

    response = update_colis(
        Mock(),
        1,
        ColisUpdate(livreur_id=None),
        colis_repository,
        client_repository,
        destinataire_repository,
        zone_repository,
        livreur_repository,
    )

    assert response.livreur_id is None


def test_update_colis_rejects_null_required_field() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_id.return_value = make_colis()
    client_repository, destinataire_repository, zone_repository, livreur_repository = (
        _related_repositories()
    )

    with pytest.raises(BusinessRuleException):
        update_colis(
            Mock(),
            1,
            ColisUpdate(statut=None),
            colis_repository,
            client_repository,
            destinataire_repository,
            zone_repository,
            livreur_repository,
        )


def test_update_colis_rejects_duplicate_numero() -> None:
    colis_repository = Mock(spec=ColisRepositoryInterface)
    colis_repository.get_by_id.return_value = make_colis()
    colis_repository.get_by_numero.return_value = make_colis(
        colis_id=2,
        numero="TRACK-2",
    )
    client_repository, destinataire_repository, zone_repository, livreur_repository = (
        _related_repositories()
    )

    with pytest.raises(AlreadyExistsException):
        update_colis(
            Mock(),
            1,
            ColisUpdate(numero="TRACK-2"),
            colis_repository,
            client_repository,
            destinataire_repository,
            zone_repository,
            livreur_repository,
        )


def test_delete_colis_deletes_existing_record() -> None:
    repository = Mock(spec=ColisRepositoryInterface)
    repository.get_by_id.return_value = make_colis()

    assert delete_colis(Mock(), 1, repository) is True
    repository.delete.assert_called_once()

