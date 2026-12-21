from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.livreurs import mapper
from app.modules.livreurs.interfaces import LivreurRepositoryInterface
from app.modules.livreurs.schema import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)
from app.modules.zones.interfaces import ZoneRepositoryInterface


def create_livreur(
    db: Session,
    livreur_data: LivreurCreate,
    livreur_repository: LivreurRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
) -> LivreurResponse:
    if zone_repository.get_by_id(db, livreur_data.zone_id) is None:
        raise NotFoundException("Zone", livreur_data.zone_id)

    livreur = mapper.livreur_create_to_model(livreur_data)
    created_livreur = livreur_repository.create(db, livreur)

    return mapper.livreur_to_response(created_livreur)


def get_livreur_by_id(
    db: Session,
    livreur_id: int,
    livreur_repository: LivreurRepositoryInterface,
) -> LivreurResponse:
    livreur = livreur_repository.get_by_id(db, livreur_id)

    if livreur is None:
        raise NotFoundException("Livreur", livreur_id)

    return mapper.livreur_to_response(livreur)


def get_livreurs(
    db: Session,
    livreur_repository: LivreurRepositoryInterface,
) -> list[LivreurResponse]:
    return [
        mapper.livreur_to_response(livreur)
        for livreur in livreur_repository.get_all(db)
    ]


def update_livreur(
    db: Session,
    livreur_id: int,
    livreur_data: LivreurUpdate,
    livreur_repository: LivreurRepositoryInterface,
    zone_repository: ZoneRepositoryInterface,
) -> LivreurResponse:
    livreur = livreur_repository.get_by_id(db, livreur_id)
    if livreur is None:
        raise NotFoundException("Livreur", livreur_id)

    update_data = livreur_data.model_dump(exclude_unset=True)
    required_fields = {
        "nom",
        "prenom",
        "email",
        "vehicule",
        "zone_id",
        "is_active",
    }
    for field in required_fields.intersection(update_data):
        if update_data[field] is None:
            raise BusinessRuleException(
                f"Le champ {field} ne peut pas être null."
            )

    zone_id = update_data.get("zone_id")
    if zone_id is not None and zone_repository.get_by_id(db, zone_id) is None:
        raise NotFoundException("Zone", zone_id)

    mapper.update_livreur_model(livreur, livreur_data)
    updated_livreur = livreur_repository.update(db, livreur)

    return mapper.livreur_to_response(updated_livreur)


def delete_livreur(
    db: Session,
    livreur_id: int,
    livreur_repository: LivreurRepositoryInterface,
) -> bool:
    livreur = livreur_repository.get_by_id(db, livreur_id)
    if livreur is None:
        raise NotFoundException("Livreur", livreur_id)

    livreur_repository.delete(db, livreur)

    return True
