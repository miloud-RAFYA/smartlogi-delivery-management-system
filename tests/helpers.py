from datetime import UTC, datetime
from decimal import Decimal

from app.modules.clients.model import Client
from app.modules.deliveries.model import Delivery
from app.modules.delivery_history.model import DeliveryHistory
from app.modules.packages.model import Package
from app.modules.recipients.model import Recipient
from app.modules.zones.model import Zone


def make_client(client_id: int | None = 1) -> Client:
    return Client(
        id=client_id,
        last_name="Ada",
        first_name="Lovelace",
        phone="0600000000",
        email=None,
        address=None,
        created_at=datetime.now(UTC),
    )


def make_recipient(
    recipient_id: int | None = 1,
    client_id: int = 1,
) -> Recipient:
    return Recipient(
        id=recipient_id,
        client_id=client_id,
        last_name="Grace",
        first_name="Hopper",
        phone="0611111111",
        address="1 Test Street",
        city="Paris",
        created_at=datetime.now(UTC),
    )


def make_zone(
    zone_id: int | None = 1,
    code: str = "ZONE-1",
) -> Zone:
    now = datetime.now(UTC)
    return Zone(
        id=zone_id,
        name="Central",
        code=code,
        city="Paris",
        description=None,
        is_active=True,
        created_at=now,
        updated_at=now,
    )


def make_delivery(
    delivery_id: int | None = 1,
    zone_id: int = 1,
    email: str = "delivery@example.com",
) -> Delivery:
    now = datetime.now(UTC)
    return Delivery(
        id=delivery_id,
        last_name="Sam",
        first_name="Test",
        email=email,
        vehicle="Bicycle",
        zone_id=zone_id,
        is_active=True,
        created_at=now,
        updated_at=now,
    )


def make_package(
    package_id: int | None = 1,
    tracking_number: str = "TRACK-1",
    client_id: int = 1,
    recipient_id: int = 1,
    zone_id: int = 1,
    delivery_id: int | None = None,
) -> Package:
    return Package(
        id=package_id,
        tracking_number=tracking_number,
        description=None,
        weight=Decimal("1.25"),
        status="pending",
        priority="normal",
        destination_city="Paris",
        created_at=datetime.now(UTC),
        delivery_proof=None,
        client_id=client_id,
        recipient_id=recipient_id,
        zone_id=zone_id,
        delivery_id=delivery_id,
    )


def make_delivery_history(
    delivery_history_id: int | None = 1,
    package_id: int = 1,
) -> DeliveryHistory:
    return DeliveryHistory(
        id=delivery_history_id,
        package_id=package_id,
        status="in_transit",
        changed_at=datetime.now(UTC),
        comment=None,
    )
