from unittest.mock import Mock

import pytest

from app.modules.clients.model import Client
from app.modules.users.model import User, UserRole
from app.modules.users.service import (
    EmailAlreadyExistsError,
    InitialManagerAlreadyExistsError,
    UserService,
)


def test_register_client_creates_client_and_client_role_user(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = Mock()
    repository.get_by_email.return_value = None

    def persist_account(client: Client, user: User) -> User:
        client.id = 17
        user.client_id = client.id
        return user

    repository.add_client_account.side_effect = persist_account
    monkeypatch.setattr(
        "app.modules.users.service.UserRepository",
        Mock(return_value=repository),
    )
    monkeypatch.setattr(
        "app.modules.users.service.hash_password",
        Mock(return_value="hashed-password"),
    )

    user = UserService(Mock()).register_client(
        email="CLIENT@example.test",
        password="StrongPassword123",
        last_name="Client",
        first_name="New",
        phone="0612345678",
        address="1 Main Street",
    )

    assert user.role == UserRole.CLIENT
    assert user.email == "client@example.test"
    assert user.client_id == 17
    assert user.delivery_id is None
    client, registered_user = repository.add_client_account.call_args.args
    assert client.email is None
    assert registered_user.hashed_password == "hashed-password"


def test_register_client_rejects_duplicate_email(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = Mock()
    repository.get_by_email.return_value = object()
    monkeypatch.setattr(
        "app.modules.users.service.UserRepository",
        Mock(return_value=repository),
    )

    with pytest.raises(EmailAlreadyExistsError):
        UserService(Mock()).register_client(
            email="client@example.test",
            password="StrongPassword123",
            last_name="Client",
            first_name="New",
            phone="0612345678",
            address=None,
        )

    repository.add_client_account.assert_not_called()


def test_create_initial_manager_uses_locked_one_time_provisioning(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = Mock()
    repository.manager_exists.return_value = False
    repository.get_by_email.return_value = None
    session = Mock()
    monkeypatch.setattr(
        "app.modules.users.service.UserRepository",
        Mock(return_value=repository),
    )
    monkeypatch.setattr(
        "app.modules.users.service.hash_password",
        Mock(return_value="hashed-password"),
    )

    user = UserService(session).create_initial_manager(
        email="manager@example.com",
        password="StrongPassword123",
    )

    assert user.role == UserRole.MANAGER
    assert user.client_id is None
    assert user.delivery_id is None
    assert user.hashed_password == "hashed-password"
    repository.lock_manager_creation.assert_called_once()
    repository.manager_exists.assert_called_once()
    repository.add.assert_called_once()
    session.commit.assert_called_once()


def test_create_initial_manager_refuses_existing_manager(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = Mock()
    repository.manager_exists.return_value = True
    session = Mock()
    monkeypatch.setattr(
        "app.modules.users.service.UserRepository",
        Mock(return_value=repository),
    )

    with pytest.raises(InitialManagerAlreadyExistsError):
        UserService(session).create_initial_manager(
            email="manager@example.com",
            password="StrongPassword123",
        )

    repository.lock_manager_creation.assert_called_once()
    repository.add.assert_not_called()
    session.rollback.assert_called_once()


def test_create_initial_manager_rejects_duplicate_email(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = Mock()
    repository.manager_exists.return_value = False
    repository.get_by_email.return_value = Mock()
    session = Mock()
    monkeypatch.setattr(
        "app.modules.users.service.UserRepository",
        Mock(return_value=repository),
    )

    with pytest.raises(EmailAlreadyExistsError):
        UserService(session).create_initial_manager(
            email="manager@example.com",
            password="StrongPassword123",
        )

    repository.lock_manager_creation.assert_called_once()
    repository.add.assert_not_called()
    session.rollback.assert_called_once()
