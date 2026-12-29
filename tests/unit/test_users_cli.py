from unittest.mock import MagicMock, Mock

from app.modules.users import cli
from app.modules.users.service import InitialManagerAlreadyExistsError


def _mock_cli_dependencies(monkeypatch, service: Mock) -> Mock:
    session_context = MagicMock()
    session_context.__enter__.return_value = Mock()
    session_factory = Mock(return_value=session_context)
    monkeypatch.setattr(cli, "SessionLocal", session_factory)
    monkeypatch.setattr(cli, "UserService", Mock(return_value=service))
    monkeypatch.setattr("builtins.input", lambda _prompt: "manager@example.com")
    monkeypatch.setattr(
        cli,
        "getpass",
        Mock(side_effect=["StrongPassword123", "StrongPassword123"]),
    )

    return session_factory


def test_initial_manager_cli_prompts_and_creates_account(
    monkeypatch,
    capsys,
) -> None:
    service = Mock()
    session_factory = _mock_cli_dependencies(monkeypatch, service)

    result = cli.main()

    assert result == 0
    assert capsys.readouterr().out == "Initial MANAGER account created.\n"
    session_factory.assert_called_once()
    service.create_initial_manager.assert_called_once_with(
        email="manager@example.com",
        password="StrongPassword123",
    )


def test_initial_manager_cli_does_not_recreate_existing_manager(
    monkeypatch,
    capsys,
) -> None:
    service = Mock()
    service.create_initial_manager.side_effect = InitialManagerAlreadyExistsError
    _mock_cli_dependencies(monkeypatch, service)

    result = cli.main()

    assert result == 1
    assert capsys.readouterr().err == "An initial manager account already exists.\n"


def test_initial_manager_cli_rejects_password_mismatch(
    monkeypatch,
    capsys,
) -> None:
    service = Mock()
    session_factory = _mock_cli_dependencies(monkeypatch, service)
    cli.getpass.side_effect = ["StrongPassword123", "DifferentPassword123"]

    result = cli.main()

    assert result == 2
    assert capsys.readouterr().err == "Passwords do not match.\n"
    session_factory.assert_not_called()
    service.create_initial_manager.assert_not_called()
