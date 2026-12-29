from unittest.mock import Mock

import pytest

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.recipients.interfaces import RecipientRepositoryInterface
from app.modules.recipients.schema import (
    RecipientCreate,
    RecipientUpdate,
)
from app.modules.recipients.service import (
    create_recipient,
    get_recipients_by_client,
    update_recipient,
)
from tests.helpers import make_client, make_recipient


def test_create_recipient_requires_existing_client() -> None:
    client_repository = Mock(spec=ClientRepositoryInterface)
    client_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundException):
        create_recipient(
            Mock(),
            RecipientCreate(
                client_id=17,
                last_name="Grace",
                first_name="Hopper",
                phone="0611111111",
                address="1 Test Street",
                city="Paris",
            ),
            Mock(spec=RecipientRepositoryInterface),
            client_repository,
        )


def test_create_recipient_returns_response() -> None:
    client_repository = Mock(spec=ClientRepositoryInterface)
    client_repository.get_by_id.return_value = make_client()
    repository = Mock(spec=RecipientRepositoryInterface)
    repository.create.return_value = make_recipient()

    response = create_recipient(
        Mock(),
        RecipientCreate(
            client_id=1,
            last_name="Grace",
            first_name="Hopper",
            phone="0611111111",
            address="1 Test Street",
            city="Paris",
        ),
        repository,
        client_repository,
    )

    assert response.id == 1
    assert response.client_id == 1


def test_update_recipient_rejects_explicit_null() -> None:
    repository = Mock(spec=RecipientRepositoryInterface)
    repository.get_by_id.return_value = make_recipient()

    with pytest.raises(BusinessRuleException):
        update_recipient(
            Mock(),
            1,
            RecipientUpdate(last_name=None),
            repository,
            Mock(spec=ClientRepositoryInterface),
        )


def test_get_recipients_by_client_returns_matches() -> None:
    client_repository = Mock(spec=ClientRepositoryInterface)
    client_repository.get_by_id.return_value = make_client()
    repository = Mock(spec=RecipientRepositoryInterface)
    repository.get_by_client_id.return_value = [make_recipient()]

    results = get_recipients_by_client(
        Mock(),
        1,
        repository,
        client_repository,
    )

    assert [item.id for item in results] == [1]


def test_update_recipient_persists_valid_changes() -> None:
    repository = Mock(spec=RecipientRepositoryInterface)
    recipient = make_recipient()
    repository.get_by_id.return_value = recipient
    repository.update.return_value = recipient

    result = update_recipient(
        Mock(),
        1,
        RecipientUpdate(last_name="Augusta"),
        repository,
        Mock(spec=ClientRepositoryInterface),
    )

    assert result is not None
    assert result.last_name == "Augusta"
    repository.update.assert_called_once()


def test_delete_recipient_returns_true_when_found() -> None:
    from app.modules.recipients.service import delete_recipient

    repository = Mock(spec=RecipientRepositoryInterface)
    repository.get_by_id.return_value = make_recipient()

    assert delete_recipient(Mock(), 1, repository) is True
    repository.delete.assert_called_once()
