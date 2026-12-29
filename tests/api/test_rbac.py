from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.modules.users.dependencies import get_current_user, get_user_service
from app.modules.users.model import User, UserRole
from tests.helpers import (
    make_client,
    make_delivery,
    make_delivery_history,
    make_package,
    make_recipient,
    make_zone,
)


def _user(
    role: UserRole,
    *,
    client_id: int | None = None,
    delivery_id: int | None = None,
) -> User:
    return User(
        id=100,
        email="test-user@example.com",
        hashed_password="not-used",
        role=role,
        client_id=client_id,
        delivery_id=delivery_id,
        created_at=datetime.now(UTC),
    )


def _as_user(
    role: UserRole,
    *,
    client_id: int | None = None,
    delivery_id: int | None = None,
) -> None:
    user = _user(role, client_id=client_id, delivery_id=delivery_id)
    app.dependency_overrides[get_current_user] = lambda: user


PROTECTED_REQUESTS = (
    ("GET", "/clients/", None),
    ("GET", "/clients/1", None),
    ("POST", "/clients/", {"last_name": "Test", "first_name": "Client", "phone": "0612345678"}),
    ("PUT", "/clients/1", {"last_name": "Updated"}),
    ("DELETE", "/clients/1", None),
    ("GET", "/recipients/", None),
    ("GET", "/recipients/1", None),
    ("GET", "/recipients/client/1", None),
    ("POST", "/recipients/", {"client_id": 1, "last_name": "Test", "first_name": "Recipient", "phone": "0612345678", "address": "Main Street", "city": "Paris"}),
    ("PUT", "/recipients/1", {"last_name": "Updated"}),
    ("DELETE", "/recipients/1", None),
    ("GET", "/deliveries/", None),
    ("GET", "/deliveries/1", None),
    ("POST", "/deliveries/", {"last_name": "Test", "first_name": "Delivery", "email": "delivery@example.test", "vehicle": "Van", "zone_id": 1}),
    ("PUT", "/deliveries/1", {"last_name": "Updated"}),
    ("DELETE", "/deliveries/1", None),
    ("GET", "/packages/", None),
    ("GET", "/packages/1", None),
    ("POST", "/packages/", {"tracking_number": "TRACK-1", "weight": "1.0", "destination_city": "Paris", "client_id": 1, "recipient_id": 1, "zone_id": 1}),
    ("PUT", "/packages/1", {"description": "Updated"}),
    ("DELETE", "/packages/1", None),
    ("GET", "/delivery-history/", None),
    ("GET", "/delivery-history/1", None),
    ("GET", "/delivery-history/packages/1", None),
    ("POST", "/delivery-history/", {"package_id": 1, "status": "in_transit"}),
    ("PUT", "/delivery-history/1", {"status": "delivered"}),
    ("DELETE", "/delivery-history/1", None),
    ("GET", "/zones/", None),
    ("GET", "/zones/active", None),
    ("GET", "/zones/code/ZONE-1", None),
    ("GET", "/zones/1", None),
    ("POST", "/zones/", {"name": "Central", "code": "ZONE-1", "city": "Paris"}),
    ("PUT", "/zones/1", {"name": "Updated"}),
    ("DELETE", "/zones/1", None),
    ("GET", "/auth/me", None),
    ("GET", "/auth/manager-only", None),
    (
        "POST",
        "/auth/users",
        {
            "email": "delivery@example.com",
            "password": "StrongPassword123",
            "role": "DELIVERY",
            "delivery_id": 1,
        },
    ),
)


@pytest.mark.parametrize(("method", "path", "body"), PROTECTED_REQUESTS)
def test_protected_routes_require_authentication(
    unauthenticated_api_client: tuple[TestClient, dict[str, Mock]],
    method: str,
    path: str,
    body: dict[str, object] | None,
) -> None:
    client, _ = unauthenticated_api_client

    response = client.request(method, path, json=body)

    assert response.status_code == 401


def test_invalid_bearer_token_returns_401(
    unauthenticated_api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = unauthenticated_api_client

    response = client.get(
        "/packages/",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_client_can_read_own_client_record(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["clients"].get_by_id.return_value = make_client(1)

    response = client.get("/clients/1")

    assert response.status_code == 200


def test_client_cannot_update_another_client(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["clients"].get_by_id.return_value = make_client(2)

    response = client.put("/clients/2", json={"last_name": "Changed"})

    assert response.status_code == 403
    repositories["clients"].update.assert_not_called()


def test_client_gets_404_for_missing_client_record(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = api_client
    _as_user(UserRole.CLIENT, client_id=1)

    response = client.get("/clients/999")

    assert response.status_code == 404


def test_client_can_update_own_recipient_without_resending_owner_id(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    recipient = make_recipient(client_id=1)
    repositories["recipients"].get_by_id.return_value = recipient
    repositories["recipients"].update.return_value = recipient

    response = client.put("/recipients/1", json={"last_name": "Updated"})

    assert response.status_code == 200
    assert response.json()["last_name"] == "Updated"


def test_client_cannot_transfer_recipient(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["recipients"].get_by_id.return_value = make_recipient(client_id=1)

    response = client.put("/recipients/1", json={"client_id": 2})

    assert response.status_code == 403
    repositories["recipients"].update.assert_not_called()


def test_delivery_can_read_recipient_for_assigned_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)
    repositories["recipients"].get_by_id.return_value = make_recipient(client_id=2)
    repositories["recipients"].is_assigned_to_delivery.return_value = True

    response = client.get("/recipients/1")

    assert response.status_code == 200


def test_delivery_cannot_read_unassigned_recipient(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)
    repositories["recipients"].get_by_id.return_value = make_recipient(client_id=2)
    repositories["recipients"].is_assigned_to_delivery.return_value = False

    response = client.get("/recipients/1")

    assert response.status_code == 403


def test_client_cannot_create_package_for_another_client(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)

    response = client.post(
        "/packages/",
        json={
            "tracking_number": "TRACK-2",
            "weight": "1.0",
            "destination_city": "Paris",
            "client_id": 2,
            "recipient_id": 1,
            "zone_id": 1,
        },
    )

    assert response.status_code == 403
    repositories["package"].create.assert_not_called()


def test_client_can_create_package_for_self_with_own_recipient(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["clients"].get_by_id.return_value = make_client(1)
    repositories["recipients"].get_by_id.return_value = make_recipient(client_id=1)
    repositories["zones"].get_by_id.return_value = make_zone()
    repositories["package"].get_by_tracking_number.return_value = None
    repositories["package"].create.return_value = make_package(client_id=1)

    response = client.post(
        "/packages/",
        json={
            "tracking_number": "TRACK-1",
            "weight": "1.0",
            "destination_city": "Paris",
            "client_id": 1,
            "recipient_id": 1,
            "zone_id": 1,
        },
    )

    assert response.status_code == 201
    assert repositories["package"].create.call_count == 1, (
        response.text,
        repositories["package"].mock_calls,
    )


def test_client_cannot_assign_delivery_to_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)

    response = client.post(
        "/packages/",
        json={
            "tracking_number": "TRACK-2",
            "weight": "1.0",
            "destination_city": "Paris",
            "client_id": 1,
            "recipient_id": 1,
            "zone_id": 1,
            "delivery_id": 7,
        },
    )

    assert response.status_code == 403
    repositories["package"].create.assert_not_called()


def test_client_cannot_update_ownership_or_status_fields(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["package"].get_by_id.return_value = make_package(client_id=1)

    response = client.put("/packages/1", json={"delivery_id": 7})

    assert response.status_code == 403
    repositories["package"].update.assert_not_called()


def test_client_cannot_transfer_package_to_another_client(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["package"].get_by_id.return_value = make_package(client_id=1)

    response = client.put("/packages/1", json={"client_id": 2})

    assert response.status_code == 403
    repositories["package"].update.assert_not_called()


def test_client_can_update_limited_fields_of_own_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    package = make_package(client_id=1)
    repositories["package"].get_by_id.return_value = package
    repositories["package"].update.return_value = package
    repositories["clients"].get_by_id.return_value = make_client(1)
    repositories["recipients"].get_by_id.return_value = make_recipient(client_id=1)
    repositories["zones"].get_by_id.return_value = make_zone()

    response = client.put("/packages/1", json={"description": "Fragile"})

    assert response.status_code == 200
    assert response.json()["description"] == "Fragile"
    assert repositories["package"].update.call_count == 1, (
        response.text,
        repositories["package"].mock_calls,
    )


def test_client_package_list_uses_client_scoped_query(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["package"].get_by_client_id.return_value = [
        make_package(client_id=1)
    ]
    response = client.get("/packages/")

    assert response.status_code == 200
    assert [item["client_id"] for item in response.json()] == [1]
    repositories["package"].get_by_client_id.assert_called_once_with(None, 1)
    repositories["package"].get_all.assert_not_called()


def test_client_cannot_read_another_clients_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["package"].get_by_id.return_value = make_package(client_id=2)

    response = client.get("/packages/1")

    assert response.status_code == 403


def test_delivery_can_read_only_assigned_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)
    repositories["package"].get_by_id.return_value = make_package(delivery_id=7)

    response = client.get("/packages/1")

    assert response.status_code == 200


def test_delivery_cannot_read_another_delivery_persons_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)
    repositories["package"].get_by_id.return_value = make_package(delivery_id=8)

    response = client.get("/packages/1")

    assert response.status_code == 403


def test_delivery_package_list_uses_assignment_scoped_query(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)
    repositories["package"].get_by_delivery_id.return_value = [
        make_package(delivery_id=7)
    ]

    response = client.get("/packages/")

    assert response.status_code == 200
    assert [item["delivery_id"] for item in response.json()] == [7]
    repositories["package"].get_by_delivery_id.assert_called_once_with(
        None,
        7,
    )
    repositories["package"].get_all.assert_not_called()


def test_delivery_cannot_update_package_before_workflow_is_defined(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)
    repositories["package"].get_by_id.return_value = make_package(delivery_id=7)

    response = client.put("/packages/1", json={"status": "in_transit"})

    assert response.status_code == 403
    repositories["package"].update.assert_not_called()


def test_client_can_read_delivery_for_own_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["deliveries"].get_by_id.return_value = make_delivery(7)
    repositories["deliveries"].is_assigned_to_client.return_value = True

    response = client.get("/deliveries/7")

    assert response.status_code == 200


def test_client_cannot_read_unrelated_delivery(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["deliveries"].get_by_id.return_value = make_delivery(7)
    repositories["deliveries"].is_assigned_to_client.return_value = False

    response = client.get("/deliveries/7")

    assert response.status_code == 403


def test_delivery_can_read_only_own_profile(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)
    repositories["deliveries"].get_by_id.return_value = make_delivery(7)

    response = client.get("/deliveries/7")

    assert response.status_code == 200


def test_delivery_cannot_read_another_profile(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)
    repositories["deliveries"].get_by_id.return_value = make_delivery(8)

    response = client.get("/deliveries/8")

    assert response.status_code == 403


def test_only_manager_can_mutate_delivery_profile(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.DELIVERY, delivery_id=7)

    response = client.put("/deliveries/7", json={"vehicle": "Truck"})

    assert response.status_code == 403
    repositories["deliveries"].update.assert_not_called()


def test_client_can_read_history_for_own_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["package"].get_by_id.return_value = make_package(client_id=1)
    repositories["delivery_history"].get_by_package_id.return_value = [
        make_delivery_history()
    ]

    response = client.get("/delivery-history/packages/1")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_client_cannot_read_history_for_another_clients_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["package"].get_by_id.return_value = make_package(client_id=2)

    response = client.get("/delivery-history/packages/1")

    assert response.status_code == 403
    repositories["delivery_history"].get_by_package_id.assert_not_called()


def test_client_can_read_zones_but_cannot_manage_them(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, repositories = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    repositories["zones"].get_all.return_value = [make_zone()]

    response = client.get("/zones/")
    assert response.status_code == 200

    update_response = client.put("/zones/1", json={"name": "Changed"})
    assert update_response.status_code == 403
    repositories["zones"].update.assert_not_called()


def test_public_registration_creates_client_not_requested_role(
    unauthenticated_api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = unauthenticated_api_client
    service = Mock()
    service.register_client.return_value = _user(UserRole.CLIENT, client_id=4)
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.post(
        "/auth/register",
        json={
            "email": "new-client@example.com",
            "password": "StrongPassword123",
            "last_name": "Client",
            "first_name": "New",
            "phone": "0612345678",
            "role": "MANAGER",
            "client_id": 999,
        },
    )

    assert response.status_code == 201, response.text
    assert response.json()["role"] == UserRole.CLIENT.value
    service.register_client.assert_called_once_with(
        email="new-client@example.com",
        password="StrongPassword123",
        last_name="Client",
        first_name="New",
        phone="0612345678",
        address=None,
    )


def test_only_manager_can_create_delivery_accounts(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = api_client
    _as_user(UserRole.CLIENT, client_id=1)
    service = Mock()
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.post(
        "/auth/users",
        json={
            "email": "delivery@example.com",
            "password": "StrongPassword123",
            "role": "DELIVERY",
            "delivery_id": 7,
        },
    )

    assert response.status_code == 403
    service.create_user.assert_not_called()


def test_manager_can_create_delivery_account(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = api_client
    service = Mock()
    service.create_user.return_value = _user(UserRole.DELIVERY, delivery_id=7)
    app.dependency_overrides[get_user_service] = lambda: service

    response = client.post(
        "/auth/users",
        json={
            "email": "delivery@example.com",
            "password": "StrongPassword123",
            "role": "DELIVERY",
            "delivery_id": 7,
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == UserRole.DELIVERY.value
    service.create_user.assert_called_once_with(
        email="delivery@example.com",
        password="StrongPassword123",
        role=UserRole.DELIVERY,
        client_id=None,
        delivery_id=7,
    )
