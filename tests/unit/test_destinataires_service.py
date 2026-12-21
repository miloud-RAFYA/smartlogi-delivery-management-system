from unittest.mock import Mock

import pytest

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.destinataires.interfaces import DestinataireRepositoryInterface
from app.modules.destinataires.schema import (
    DestinataireCreate,
    DestinataireUpdate,
)
from app.modules.destinataires.service import (
    create_destinataire,
    delete_destinataire,
    get_destinataires_by_client,
    update_destinataire,
)
from tests.helpers import make_client, make_destinataire


def test_create_destinataire_requires_existing_client() -> None:
    client_repository = Mock(spec=ClientRepositoryInterface)
    client_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        create_destinataire(
            Mock(),
            DestinataireCreate(
                client_id=17,
                nom="Grace",
                prenom="Hopper",
                telephone="0611111111",
                adresse="1 rue des tests",
                ville="Paris",
            ),
            Mock(spec=DestinataireRepositoryInterface),
            client_repository,
        )


def test_create_destinataire_returns_response() -> None:
    client_repository = Mock(spec=ClientRepositoryInterface)
    client_repository.get_by_id.return_value = make_client()
    repository = Mock(spec=DestinataireRepositoryInterface)
    repository.create.return_value = make_destinataire()

    response = create_destinataire(
        Mock(),
        DestinataireCreate(
            client_id=1,
            nom="Grace",
            prenom="Hopper",
            telephone="0611111111",
            adresse="1 rue des tests",
            ville="Paris",
        ),
        repository,
        client_repository,
    )

    assert response.id == 1
    assert response.client_id == 1


def test_update_destinataire_rejects_explicit_null() -> None:
    repository = Mock(spec=DestinataireRepositoryInterface)
    repository.get_by_id.return_value = make_destinataire()

    with pytest.raises(BusinessRuleException):
        update_destinataire(
            Mock(),
            1,
            DestinataireUpdate(nom=None),
            repository,
            Mock(spec=ClientRepositoryInterface),
        )


def test_get_destinataires_by_client_returns_matches() -> None:
    client_repository = Mock(spec=ClientRepositoryInterface)
    client_repository.get_by_id.return_value = make_client()
    repository = Mock(spec=DestinataireRepositoryInterface)
    repository.get_by_client_id.return_value = [make_destinataire()]

    results = get_destinataires_by_client(
        Mock(),
        1,
        repository,
        client_repository,
    )

    assert [item.id for item in results] == [1]


def test_update_destinataire_persists_valid_changes() -> None:
    repository = Mock(spec=DestinataireRepositoryInterface)
    destinataire = make_destinataire()
    repository.get_by_id.return_value = destinataire
    repository.update.return_value = destinataire

    result = update_destinataire(
        Mock(),
        1,
        DestinataireUpdate(nom="Augusta"),
        repository,
        Mock(spec=ClientRepositoryInterface),
    )

    assert result is not None
    assert result.nom == "Augusta"
    repository.update.assert_called_once()


def test_delete_destinataire_returns_true_when_found() -> None:
    from app.modules.destinataires.service import delete_destinataire

    repository = Mock(spec=DestinataireRepositoryInterface)
    repository.get_by_id.return_value = make_destinataire()

    assert delete_destinataire(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
