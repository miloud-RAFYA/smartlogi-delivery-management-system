from datetime import datetime, timezone
from decimal import Decimal

from app.modules.clients.model import Client
from app.modules.colis.model import Colis
from app.modules.destinataires.model import Destinataire
from app.modules.historique.model import Historique
from app.modules.livreurs.model import Livreur
from app.modules.zones.model import Zone


def make_client(client_id: int | None = 1) -> Client:
    return Client(
        id=client_id,
        nom="Ada",
        prenom="Lovelace",
        telephone="0600000000",
        email=None,
        adresse=None,
        created_at=datetime.now(timezone.utc),
    )


def make_destinataire(
    destinataire_id: int | None = 1,
    client_id: int = 1,
) -> Destinataire:
    return Destinataire(
        id=destinataire_id,
        client_id=client_id,
        nom="Grace",
        prenom="Hopper",
        telephone="0611111111",
        adresse="1 rue des tests",
        ville="Paris",
        created_at=datetime.now(timezone.utc),
    )


def make_zone(
    zone_id: int | None = 1,
    code: str = "ZONE-1",
) -> Zone:
    now = datetime.now(timezone.utc)
    return Zone(
        id=zone_id,
        nom="Centre",
        code=code,
        ville="Paris",
        description=None,
        is_active=True,
        created_at=now,
        updated_at=now,
    )


def make_livreur(
    livreur_id: int | None = 1,
    zone_id: int = 1,
    email: str = "courier@example.com",
) -> Livreur:
    now = datetime.now(timezone.utc)
    return Livreur(
        id=livreur_id,
        nom="Sam",
        prenom="Test",
        email=email,
        vehicule="Vélo",
        zone_id=zone_id,
        is_active=True,
        created_at=now,
        updated_at=now,
    )


def make_colis(
    colis_id: int | None = 1,
    numero: str = "TRACK-1",
    client_id: int = 1,
    destinataire_id: int = 1,
    zone_id: int = 1,
    livreur_id: int | None = None,
) -> Colis:
    return Colis(
        id=colis_id,
        numero=numero,
        description=None,
        poids=Decimal("1.25"),
        statut="en_attente",
        priorite="normale",
        ville_destination="Paris",
        date_creation=datetime.now(timezone.utc),
        preuve_livraison=None,
        client_id=client_id,
        destinataire_id=destinataire_id,
        zone_id=zone_id,
        livreur_id=livreur_id,
    )


def make_historique(
    historique_id: int | None = 1,
    colis_id: int = 1,
) -> Historique:
    return Historique(
        id=historique_id,
        colis_id=colis_id,
        statut="en_transit",
        date_changement=datetime.now(timezone.utc),
        commentaire=None,
    )
