from sqlalchemy.orm import Session

from app.core.exceptions import (
    AlreadyExistsException,
    BusinessRuleException,
    NotFoundException,
)
from app.modules.clients.interfaces import ClientRepositoryInterface
from app.modules.colis import mapper
from app.modules.colis.interfaces import ColisRepositoryInterface
from app.modules.colis.schema import ColisCreate, ColisResponse, ColisUpdate
from app.modules.destinataires.interfaces import DestinataireRepositoryInterface
from app.modules.livreurs.interfaces import LivreurRepositoryInterface
from app.modules.zones.interfaces import ZoneRepositoryInterface


def _validate_relations(
    db: Session,
    data: dict[str, object],
    client_repository: ClientRepositoryInterface,
    destinataire_repository: DestinataireRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
    livreur_repository: LivreurRepositoryInterface,
) -> None:

    # Vérifier le Client
    client_id = data.get("client_id")

    if client_id is not None:
        if not isinstance(client_id, int):
            raise BusinessRuleException("client_id doit être un entier.")

        if client_repository.get_by_id(db, client_id) is None:
            raise NotFoundException("Client", client_id)

    # Vérifier le Destinataire
    destinataire_id = data.get("destinataire_id")

    if destinataire_id is not None:
        if not isinstance(destinataire_id, int):
            raise BusinessRuleException(
                "destinataire_id doit être un entier."
            )

        if destinataire_repository.get_by_id(db, destinataire_id) is None:
            raise NotFoundException("Destinataire", destinataire_id)

    # Vérifier la Zone
    zone_id = data.get("zone_id")

    if zone_id is not None:
        if not isinstance(zone_id, int):
            raise BusinessRuleException("zone_id doit être un entier.")

        if zone_repository.get_by_id(db, zone_id) is None:
            raise NotFoundException("Zone", zone_id)

    # Vérifier le Livreur
    livreur_id = data.get("livreur_id")

    if livreur_id is not None:
        if not isinstance(livreur_id, int):
            raise BusinessRuleException("livreur_id doit être un entier.")

        if livreur_repository.get_by_id(db, livreur_id) is None:
            raise NotFoundException("Livreur", livreur_id)

def create_colis(
    db: Session,
    colis_data: ColisCreate,
    colis_repository: ColisRepositoryInterface,
    client_repository: ClientRepositoryInterface,
    destinataire_repository: DestinataireRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
    livreur_repository: LivreurRepositoryInterface,
) -> ColisResponse:
    if colis_repository.get_by_numero(db, colis_data.numero) is not None:
        raise AlreadyExistsException("Colis number")

    _validate_relations(
        db,
        colis_data.model_dump(),
        client_repository,
        destinataire_repository,
        zone_repository,
        livreur_repository,
    )
    colis = mapper.colis_create_to_model(colis_data)
    created_colis = colis_repository.create(db, colis)

    return mapper.colis_to_response(created_colis)


def get_colis_by_id(
    db: Session,
    colis_id: int,
    colis_repository: ColisRepositoryInterface,
) -> ColisResponse:
    colis = colis_repository.get_by_id(db, colis_id)
    if colis is None:
        raise NotFoundException("Colis", colis_id)

    return mapper.colis_to_response(colis)


def get_colis(
    db: Session,
    colis_repository: ColisRepositoryInterface,
) -> list[ColisResponse]:
    return [
        mapper.colis_to_response(colis)
        for colis in colis_repository.get_all(db)
    ]


def update_colis(
    db: Session,
    colis_id: int,
    colis_data: ColisUpdate,
    colis_repository: ColisRepositoryInterface,
    client_repository: ClientRepositoryInterface,
    destinataire_repository: DestinataireRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
    livreur_repository: LivreurRepositoryInterface,
) -> ColisResponse:
    colis = colis_repository.get_by_id(db, colis_id)
    if colis is None:
        raise NotFoundException("Colis", colis_id)

    update_data = colis_data.model_dump(exclude_unset=True)
    required_fields = {
        "numero",
        "poids",
        "statut",
        "priorite",
        "ville_destination",
        "client_id",
        "destinataire_id",
        "zone_id",
    }
    for field in required_fields.intersection(update_data):
        if update_data[field] is None:
            raise BusinessRuleException(
                f"Le champ {field} ne peut pas être null."
            )

    numero = update_data.get("numero")
    if numero is not None:
        existing = colis_repository.get_by_numero(db, numero)
        if existing is not None and existing.id != colis.id:
            raise AlreadyExistsException("Colis number")

    _validate_relations(
        db,
        update_data,
        client_repository,
        destinataire_repository,
        zone_repository,
        livreur_repository,
    )
    mapper.update_colis_model(colis, colis_data)
    updated_colis = colis_repository.update(db, colis)

    return mapper.colis_to_response(updated_colis)


def delete_colis(
    db: Session,
    colis_id: int,
    colis_repository: ColisRepositoryInterface,
) -> bool:
    colis = colis_repository.get_by_id(db, colis_id)
    if colis is None:
        raise NotFoundException("Colis", colis_id)

    colis_repository.delete(db, colis)

    return True