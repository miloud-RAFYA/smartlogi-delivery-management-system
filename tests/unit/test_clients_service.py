from unittest.mock import Mock

import pytest

from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.clients.schema import ClientCreate, ClientUpdate
from app.modules.clients.service import (
    create_client,
    delete_client,
    get_clients,
    update_client,
)
from tests.helpers import make_client


def test_create_client_persists_mapped_model() -> None:
    repository = Mock(spec=ClientRepositoryInterface)
    repository.create.side_effect = lambda _db, client: client
    data = ClientCreate(
        last_name="Ada",
        first_name="Lovelace",
        phone="0600000000",
    )

    client = create_client(Mock(), data, repository)

    assert client.last_name == "Ada"
    repository.create.assert_called_once()


def test_update_client_rejects_null_required_field() -> None:
    repository = Mock(spec=ClientRepositoryInterface)
    repository.get_by_id.return_value = make_client()

    with pytest.raises(ValueError, match="last_name"):
        update_client(
            Mock(),
            1,
            ClientUpdate(last_name=None),
            repository,
        )

    repository.update.assert_not_called()


def test_get_clients_returns_repository_results() -> None:
    repository = Mock(spec=ClientRepositoryInterface)
    clients = [make_client()]
    repository.get_all.return_value = clients

    assert get_clients(Mock(), repository) == clients


def test_update_client_persists_valid_changes() -> None:
    repository = Mock(spec=ClientRepositoryInterface)
    client = make_client()
    repository.get_by_id.return_value = client
    repository.update.return_value = client

    result = update_client(
        Mock(),
        1,
        ClientUpdate(last_name="Augusta"),
        repository,
    )

    assert result is client
    assert result.last_name == "Augusta"
    repository.update.assert_called_once()


def test_delete_client_returns_false_when_missing() -> None:
    repository = Mock(spec=ClientRepositoryInterface)
    repository.get_by_id.return_value = None

    assert delete_client(Mock(), 99, repository) is False
    repository.delete.assert_not_called()


def test_delete_client_deletes_existing_record() -> None:
    repository = Mock(spec=ClientRepositoryInterface)
    repository.get_by_id.return_value = make_client()

    assert delete_client(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
