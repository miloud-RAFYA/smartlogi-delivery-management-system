from uuid import uuid4

from fastapi.testclient import TestClient


def test_delivery_creation_assignment_and_history(
    manager_client: TestClient,
) -> None:
    client = manager_client
    suffix = uuid4().hex

    client_response = client.post(
        "/clients/",
        json={
            "last_name": "Client",
            "first_name": "Test",
            "phone": "0600000000",
        },
    )
    assert client_response.status_code == 201
    client_id = client_response.json()["id"]

    recipient_response = client.post(
        "/recipients/",
        json={
            "client_id": client_id,
            "last_name": "Recipient",
            "first_name": "Test",
            "phone": "0611111111",
            "address": "1 Test Street",
            "city": "Paris",
        },
    )
    assert recipient_response.status_code == 201

    zone_response = client.post(
        "/zones/",
        json={
            "name": "Test Zone",
            "code": f"ZONE-{suffix}",
            "city": "Paris",
        },
    )
    assert zone_response.status_code == 201
    zone_id = zone_response.json()["id"]

    delivery_response = client.post(
        "/deliveries/",
        json={
            "last_name": "Delivery",
            "first_name": "Test",
            "email": f"delivery-{suffix}@example.com",
            "vehicle": "Velo",
            "zone_id": zone_id,
        },
    )
    assert delivery_response.status_code == 201

    parcel_response = client.post(
        "/packages/",
        json={
            "tracking_number": f"TRACK-{suffix}",
            "weight": "1.25",
            "destination_city": "Paris",
            "client_id": client_id,
            "recipient_id": recipient_response.json()["id"],
            "zone_id": zone_id,
        },
    )
    assert parcel_response.status_code == 201
    parcel_id = parcel_response.json()["id"]

    assignment_response = client.put(
        f"/packages/{parcel_id}",
        json={
            "delivery_id": delivery_response.json()["id"],
            "status": "in_transit",
        },
    )
    assert assignment_response.status_code == 200
    assert assignment_response.json()["status"] == "in_transit"

    history_response = client.post(
        "/delivery-history/",
        json={
            "package_id": parcel_id,
            "status": "in_transit",
            "comment": "Prise en charge",
        },
    )
    assert history_response.status_code == 201

    tracking_response = client.get(f"/delivery-history/packages/{parcel_id}")
    assert tracking_response.status_code == 200
    assert [entry["status"] for entry in tracking_response.json()] == ["in_transit"]
