from collections.abc import Sequence
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

COLLECTION_ROUTES: Sequence[str] = (
    "/clients/",
    "/recipients/",
    "/zones/",
    "/deliveries/",
    "/packages/",
    "/delivery-history/",
)

DETAIL_ROUTES: Sequence[str] = (
    "/clients/1",
    "/recipients/1",
    "/zones/1",
    "/deliveries/1",
    "/packages/1",
    "/delivery-history/1",
)

CREATE_ROUTES: Sequence[str] = COLLECTION_ROUTES
UPDATE_ROUTES: Sequence[str] = (
    "/clients/1",
    "/recipients/1",
    "/zones/1",
    "/deliveries/1",
    "/packages/1",
    "/delivery-history/1",
)
DELETE_ROUTES: Sequence[str] = UPDATE_ROUTES


@pytest.mark.parametrize("path", COLLECTION_ROUTES)
def test_collection_endpoints_return_empty_lists(
    api_client: tuple[TestClient, dict[str, Mock]],
    path: str,
) -> None:
    client, _ = api_client

    response = client.get(path)

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("path", DETAIL_ROUTES)
def test_detail_endpoints_return_not_found(
    api_client: tuple[TestClient, dict[str, Mock]],
    path: str,
) -> None:
    client, _ = api_client

    response = client.get(path)

    assert response.status_code == 404


@pytest.mark.parametrize("path", CREATE_ROUTES)
def test_create_endpoints_validate_request_bodies(
    api_client: tuple[TestClient, dict[str, Mock]],
    path: str,
) -> None:
    client, _ = api_client

    response = client.post(path, json={})

    assert response.status_code == 422


@pytest.mark.parametrize("path", UPDATE_ROUTES)
def test_update_endpoints_return_not_found_for_missing_records(
    api_client: tuple[TestClient, dict[str, Mock]],
    path: str,
) -> None:
    client, _ = api_client

    response = client.put(path, json={})

    assert response.status_code == 404


@pytest.mark.parametrize("path", DELETE_ROUTES)
def test_delete_endpoints_return_not_found_for_missing_records(
    api_client: tuple[TestClient, dict[str, Mock]],
    path: str,
) -> None:
    client, _ = api_client

    response = client.delete(path)

    assert response.status_code == 404


def test_active_zone_endpoint_returns_empty_list(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = api_client

    response = client.get("/zones/active")

    assert response.status_code == 200
    assert response.json() == []


def test_zone_code_endpoint_returns_not_found(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = api_client

    response = client.get("/zones/code/UNKNOWN")

    assert response.status_code == 404


def test_recipients_by_client_requires_existing_client(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = api_client

    response = client.get("/recipients/client/12")

    assert response.status_code == 404


def test_delivery_history_by_package_requires_existing_package(
    api_client: tuple[TestClient, dict[str, Mock]],
) -> None:
    client, _ = api_client

    response = client.get("/delivery-history/packages/12")

    assert response.status_code == 404
