from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.clients.repository import SqlAlchemyClientRepository
from app.modules.deliveries.repository import SqlAlchemyDeliveryRepository
from app.modules.delivery_history.repository import SqlAlchemyDeliveryHistoryRepository
from app.modules.packages.repository import SqlAlchemyPackageRepository
from app.modules.recipients.repository import (
    SqlAlchemyRecipientRepository,
)
from app.modules.zones.repository import SqlAlchemyZoneRepository
from tests.helpers import (
    make_client,
    make_delivery,
    make_delivery_history,
    make_package,
    make_recipient,
    make_zone,
)


def test_repositories_persist_bidirectional_relations(
    db_session: Session,
) -> None:
    client_repository = SqlAlchemyClientRepository()
    recipient_repository = SqlAlchemyRecipientRepository()
    zone_repository = SqlAlchemyZoneRepository()
    delivery_repository = SqlAlchemyDeliveryRepository()
    package_repository = SqlAlchemyPackageRepository()
    delivery_history_repository = SqlAlchemyDeliveryHistoryRepository()

    client = client_repository.create(db_session, make_client(None))
    recipient = recipient_repository.create(
        db_session,
        make_recipient(None, client.id),
    )
    zone = zone_repository.create(
        db_session,
        make_zone(None, f"ZONE-{uuid4().hex}"),
    )
    delivery = delivery_repository.create(
        db_session,
        make_delivery(
            None,
            zone.id,
            f"delivery-{uuid4().hex}@example.test",
        ),
    )
    package = package_repository.create(
        db_session,
        make_package(
            None,
            f"TRACK-{uuid4().hex}",
            client.id,
            recipient.id,
            zone.id,
            delivery.id,
        ),
    )
    delivery_history = delivery_history_repository.create(
        db_session,
        make_delivery_history(None, package.id),
    )

    assert recipient in client.recipients
    assert package in client.packages
    assert recipient.client.id == client.id
    assert package in recipient.packages
    assert package in zone.packages
    assert delivery in zone.deliveries
    assert package in delivery.packages
    assert delivery_history in package.delivery_history
    assert delivery_history_repository.get_by_package_id(db_session, package.id) == [
        delivery_history
    ]

    zone.name = "Updated Central Zone"
    zone_repository.update(db_session, zone)
    updated_zone = zone_repository.get_by_id(db_session, zone.id)

    assert updated_zone is not None
    assert updated_zone.name == "Updated Central Zone"
    delivery_history_repository.delete(db_session, delivery_history)
    assert (
        delivery_history_repository.get_by_id(db_session, delivery_history.id) is None
    )


def test_zone_code_unique_constraint_is_enforced(db_session: Session) -> None:
    repository = SqlAlchemyZoneRepository()
    code = f"UNIQUE-{uuid4().hex}"
    repository.create(db_session, make_zone(None, code))

    try:
        with pytest.raises(IntegrityError):
            repository.create(db_session, make_zone(None, code))
    finally:
        db_session.rollback()

    assert repository.get_by_code(db_session, code) is not None


def test_scoped_repositories_return_only_related_resources(
    db_session: Session,
) -> None:
    client_repository = SqlAlchemyClientRepository()
    recipient_repository = SqlAlchemyRecipientRepository()
    zone_repository = SqlAlchemyZoneRepository()
    delivery_repository = SqlAlchemyDeliveryRepository()
    package_repository = SqlAlchemyPackageRepository()
    history_repository = SqlAlchemyDeliveryHistoryRepository()

    client_one = client_repository.create(db_session, make_client(None))
    client_two = client_repository.create(db_session, make_client(None))
    recipient_one = recipient_repository.create(
        db_session,
        make_recipient(None, client_one.id),
    )
    recipient_two = recipient_repository.create(
        db_session,
        make_recipient(None, client_two.id),
    )
    zone = zone_repository.create(
        db_session,
        make_zone(None, f"ZONE-{uuid4().hex}"),
    )
    delivery_one = delivery_repository.create(
        db_session,
        make_delivery(None, zone.id, f"delivery-{uuid4().hex}@example.test"),
    )
    delivery_two = delivery_repository.create(
        db_session,
        make_delivery(None, zone.id, f"delivery-{uuid4().hex}@example.test"),
    )
    package_one = package_repository.create(
        db_session,
        make_package(
            None,
            f"TRACK-{uuid4().hex}",
            client_one.id,
            recipient_one.id,
            zone.id,
            delivery_one.id,
        ),
    )
    package_two = package_repository.create(
        db_session,
        make_package(
            None,
            f"TRACK-{uuid4().hex}",
            client_two.id,
            recipient_two.id,
            zone.id,
            delivery_two.id,
        ),
    )
    unassigned_package = package_repository.create(
        db_session,
        make_package(
            None,
            f"TRACK-{uuid4().hex}",
            client_one.id,
            recipient_one.id,
            zone.id,
        ),
    )
    history_one = history_repository.create(
        db_session,
        make_delivery_history(None, package_one.id),
    )
    history_repository.create(
        db_session,
        make_delivery_history(None, package_two.id),
    )

    assert {
        package.id
        for package in package_repository.get_by_client_id(db_session, client_one.id)
    } == {package_one.id, unassigned_package.id}
    assert [
        package.id
        for package in package_repository.get_by_delivery_id(
            db_session,
            delivery_one.id,
        )
    ] == [package_one.id]
    assert [
        delivery.id
        for delivery in delivery_repository.get_by_client_id(
            db_session,
            client_one.id,
        )
    ] == [delivery_one.id]
    assert delivery_repository.is_assigned_to_client(
        db_session,
        delivery_one.id,
        client_one.id,
    )
    assert not delivery_repository.is_assigned_to_client(
        db_session,
        delivery_two.id,
        client_one.id,
    )
    assert {
        record.id
        for record in history_repository.get_by_client_id(db_session, client_one.id)
    } == {history_one.id}
    assert [
        record.id
        for record in history_repository.get_by_delivery_id(
            db_session,
            delivery_one.id,
        )
    ] == [history_one.id]
    assert recipient_repository.is_assigned_to_delivery(
        db_session,
        recipient_one.id,
        delivery_one.id,
    )
    assert not recipient_repository.is_assigned_to_delivery(
        db_session,
        recipient_two.id,
        delivery_one.id,
    )
