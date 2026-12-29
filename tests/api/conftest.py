from collections.abc import Iterator
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from app.core.database import get_db
from app.main import app
from app.modules.clients.dependencies import get_client_repository
from app.modules.deliveries.dependencies import get_delivery_repository
from app.modules.delivery_history.dependencies import get_delivery_history_repository
from app.modules.packages.dependencies import get_package_repository
from app.modules.recipients.dependencies import get_recipient_repository
from app.modules.users.dependencies import get_current_user
from app.modules.users.model import User, UserRole
from app.modules.zones.dependencies import get_zone_repository


def _manager_user() -> User:
    return User(
        id=1,
        email="manager@example.com",
        hashed_password="not-used",
        role=UserRole.MANAGER,
    )


def _repository_provider(repository: Mock):
    def provide_repository() -> Mock:
        return repository

    return provide_repository


@pytest.fixture
def api_client() -> Iterator[tuple[TestClient, dict[str, Mock]]]:
    repositories = {
        "clients": Mock(),
        "recipients": Mock(),
        "zones": Mock(),
        "deliveries": Mock(),
        "package": Mock(),
        "delivery_history": Mock(),
    }

    repositories["clients"].get_by_id.return_value = None
    repositories["clients"].get_all.return_value = []
    repositories["recipients"].get_by_id.return_value = None
    repositories["recipients"].get_all.return_value = []
    repositories["recipients"].get_by_client_id.return_value = []
    repositories["zones"].get_by_id.return_value = None
    repositories["zones"].get_by_code.return_value = None
    repositories["zones"].get_all.return_value = []
    repositories["zones"].get_all_active.return_value = []
    repositories["deliveries"].get_by_id.return_value = None
    repositories["deliveries"].get_all.return_value = []
    repositories["package"].get_by_id.return_value = None
    repositories["package"].get_by_tracking_number.return_value = None
    repositories["package"].get_all.return_value = []
    repositories["delivery_history"].get_by_id.return_value = None
    repositories["delivery_history"].get_all.return_value = []
    repositories["delivery_history"].get_by_package_id.return_value = []

    providers = {
        get_client_repository: repositories["clients"],
        get_recipient_repository: repositories["recipients"],
        get_zone_repository: repositories["zones"],
        get_delivery_repository: repositories["deliveries"],
        get_package_repository: repositories["package"],
        get_delivery_history_repository: repositories["delivery_history"],
    }
    previous_overrides = app.dependency_overrides.copy()

    def override_get_db() -> None:
        return None

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = _manager_user
    for provider, repository in providers.items():
        app.dependency_overrides[provider] = _repository_provider(repository)

    try:
        with TestClient(app, raise_server_exceptions=False) as test_client:
            yield test_client, repositories
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


@pytest.fixture
def unauthenticated_api_client(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> Iterator[tuple[TestClient, dict[str, Mock]]]:
    current_user_override = app.dependency_overrides.pop(get_current_user)
    try:
        yield api_client
    finally:
        app.dependency_overrides[get_current_user] = current_user_override

@pytest.fixture
def manager_client(client: TestClient) -> Iterator[TestClient]:
    manager = User(
        id=1,
        email="manager@example.com",
        hashed_password="not-used",
        role=UserRole.MANAGER,
    )

    previous_override = app.dependency_overrides.get(get_current_user)

    app.dependency_overrides[get_current_user] = lambda: manager

    try:
        yield client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_current_user, None)
        else:
            app.dependency_overrides[get_current_user] = previous_override