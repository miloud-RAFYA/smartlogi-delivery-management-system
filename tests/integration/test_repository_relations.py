from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.clients.repository import SqlAlchemyClientRepository
from app.modules.colis.repository import SqlAlchemyColisRepository
from app.modules.destinataires.repository import (
    SqlAlchemyDestinataireRepository,
)
from app.modules.historique.repository import SqlAlchemyHistoriqueRepository
from app.modules.livreurs.repository import SqlAlchemyLivreurRepository
from app.modules.zones.repository import SqlAlchemyZoneRepository
from tests.helpers import (
    make_client,
    make_colis,
    make_destinataire,
    make_historique,
    make_livreur,
    make_zone,
)


def test_repositories_persist_bidirectional_relations(
    db_session: Session,
) -> None:
    client_repository = SqlAlchemyClientRepository()
    destinataire_repository = SqlAlchemyDestinataireRepository()
    zone_repository = SqlAlchemyZoneRepository()
    livreur_repository = SqlAlchemyLivreurRepository()
    colis_repository = SqlAlchemyColisRepository()
    historique_repository = SqlAlchemyHistoriqueRepository()

    client = client_repository.create(db_session, make_client(None))
    destinataire = destinataire_repository.create(
        db_session,
        make_destinataire(None, client.id),
    )
    zone = zone_repository.create(
        db_session,
        make_zone(None, f"ZONE-{uuid4().hex}"),
    )
    livreur = livreur_repository.create(
        db_session,
        make_livreur(
            None,
            zone.id,
            f"courier-{uuid4().hex}@example.test",
        ),
    )
    colis = colis_repository.create(
        db_session,
        make_colis(
            None,
            f"TRACK-{uuid4().hex}",
            client.id,
            destinataire.id,
            zone.id,
            livreur.id,
        ),
    )
    historique = historique_repository.create(
        db_session,
        make_historique(None, colis.id),
    )

    assert destinataire in client.destinataires
    assert colis in client.colis
    assert destinataire.client.id == client.id
    assert colis in destinataire.colis
    assert colis in zone.colis
    assert livreur in zone.livreurs
    assert colis in livreur.colis
    assert historique in colis.historiques
    assert historique_repository.get_by_colis_id(db_session, colis.id) == [
        historique
    ]

    zone.nom = "Centre modifie"
    zone_repository.update(db_session, zone)
    updated_zone = zone_repository.get_by_id(db_session, zone.id)

    assert updated_zone is not None
    assert updated_zone.nom == "Centre modifie"
    historique_repository.delete(db_session, historique)
    assert historique_repository.get_by_id(db_session, historique.id) is None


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
