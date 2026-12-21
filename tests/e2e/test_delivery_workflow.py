from uuid import uuid4

from fastapi.testclient import TestClient


def test_delivery_creation_assignment_and_history(
    client: TestClient,
) -> None:
    suffix = uuid4().hex

    client_response = client.post(
        "/clients/",
        json={
            "nom": "Client",
            "prenom": "Test",
            "telephone": "0600000000",
        },
    )
    assert client_response.status_code == 201
    client_id = client_response.json()["id"]

    recipient_response = client.post(
        "/destinataires/",
        json={
            "client_id": client_id,
            "nom": "Destinataire",
            "prenom": "Test",
            "telephone": "0611111111",
            "adresse": "1 rue des tests",
            "ville": "Paris",
        },
    )
    assert recipient_response.status_code == 201

    zone_response = client.post(
        "/zones/",
        json={
            "nom": "Zone test",
            "code": f"ZONE-{suffix}",
            "ville": "Paris",
        },
    )
    assert zone_response.status_code == 201
    zone_id = zone_response.json()["id"]

    courier_response = client.post(
        "/livreurs/",
        json={
            "nom": "Livreur",
            "prenom": "Test",
            "email": f"courier-{suffix}@example.com",
            "vehicule": "Velo",
            "zone_id": zone_id,
        },
    )
    assert courier_response.status_code == 201

    parcel_response = client.post(
        "/colis/",
        json={
            "numero": f"TRACK-{suffix}",
            "poids": "1.25",
            "ville_destination": "Paris",
            "client_id": client_id,
            "destinataire_id": recipient_response.json()["id"],
            "zone_id": zone_id,
        },
    )
    assert parcel_response.status_code == 201
    parcel_id = parcel_response.json()["id"]

    assignment_response = client.put(
        f"/colis/{parcel_id}",
        json={
            "livreur_id": courier_response.json()["id"],
            "statut": "en_transit",
        },
    )
    assert assignment_response.status_code == 200
    assert assignment_response.json()["statut"] == "en_transit"

    history_response = client.post(
        "/historique/",
        json={
            "colis_id": parcel_id,
            "statut": "en_transit",
            "commentaire": "Prise en charge",
        },
    )
    assert history_response.status_code == 201

    tracking_response = client.get(f"/historique/colis/{parcel_id}")
    assert tracking_response.status_code == 200
    assert [entry["statut"] for entry in tracking_response.json()] == [
        "en_transit"
    ]
