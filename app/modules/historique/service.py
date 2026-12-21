from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.colis.interfaces import ColisRepositoryInterface
from app.modules.historique import mapper
from app.modules.historique.interfaces import HistoriqueRepositoryInterface
from app.modules.historique.schema import (
    HistoriqueCreate,
    HistoriqueResponse,
    HistoriqueUpdate,
)


def create_historique(
    db: Session,
    historique_data: HistoriqueCreate,
    historique_repository: HistoriqueRepositoryInterface,
    colis_repository: ColisRepositoryInterface,
) -> HistoriqueResponse:
    if colis_repository.get_by_id(db, historique_data.colis_id) is None:
        raise NotFoundException("Colis", historique_data.colis_id)

    historique = mapper.historique_create_to_model(historique_data)
    created_historique = historique_repository.create(db, historique)

    return mapper.historique_to_response(created_historique)


def get_historique_by_id(
    db: Session,
    historique_id: int,
    historique_repository: HistoriqueRepositoryInterface,
) -> HistoriqueResponse:
    historique = historique_repository.get_by_id(db, historique_id)
    if historique is None:
        raise NotFoundException("Historique", historique_id)

    return mapper.historique_to_response(historique)


def get_historiques(
    db: Session,
    historique_repository: HistoriqueRepositoryInterface,
) -> list[HistoriqueResponse]:
    return [
        mapper.historique_to_response(historique)
        for historique in historique_repository.get_all(db)
    ]


def get_historiques_by_colis(
    db: Session,
    colis_id: int,
    historique_repository: HistoriqueRepositoryInterface,
    colis_repository: ColisRepositoryInterface,
) -> list[HistoriqueResponse]:
    if colis_repository.get_by_id(db, colis_id) is None:
        raise NotFoundException("Colis", colis_id)

    return [
        mapper.historique_to_response(historique)
        for historique in historique_repository.get_by_colis_id(db, colis_id)
    ]


def update_historique(
    db: Session,
    historique_id: int,
    historique_data: HistoriqueUpdate,
    historique_repository: HistoriqueRepositoryInterface,
    colis_repository: ColisRepositoryInterface,
) -> HistoriqueResponse:
    historique = historique_repository.get_by_id(db, historique_id)
    if historique is None:
        raise NotFoundException("Historique", historique_id)

    update_data = historique_data.model_dump(exclude_unset=True)
    if "statut" in update_data and update_data["statut"] is None:
        raise BusinessRuleException("Le champ statut ne peut pas être null.")
    if "colis_id" in update_data:
        colis_id = update_data["colis_id"]
        if colis_id is None:
            raise BusinessRuleException("Le champ colis_id ne peut pas être null.")
        if colis_repository.get_by_id(db, colis_id) is None:
            raise NotFoundException("Colis", colis_id)

    mapper.update_historique_model(historique, historique_data)
    updated_historique = historique_repository.update(db, historique)

    return mapper.historique_to_response(updated_historique)


def delete_historique(
    db: Session,
    historique_id: int,
    historique_repository: HistoriqueRepositoryInterface,
) -> bool:
    historique = historique_repository.get_by_id(db, historique_id)
    if historique is None:
        raise NotFoundException("Historique", historique_id)

    historique_repository.delete(db, historique)

    return True
