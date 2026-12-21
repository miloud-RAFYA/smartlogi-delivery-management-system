from fastapi import APIRouter, status

from app.modules.colis.dependencies import ColisRepository
from app.modules.historique import service
from app.modules.historique.dependencies import (
    DatabaseSession,
    HistoriqueRepository,
)
from app.modules.historique.schema import (
    HistoriqueCreate,
    HistoriqueResponse,
    HistoriqueUpdate,
)


router = APIRouter(prefix="/historique", tags=["Historique"])


@router.post(
    "/",
    response_model=HistoriqueResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_historique(
    data: HistoriqueCreate,
    db: DatabaseSession,
    historique_repository: HistoriqueRepository,
    colis_repository: ColisRepository,
) -> HistoriqueResponse:
    return service.create_historique(
        db,
        data,
        historique_repository,
        colis_repository,
    )


@router.get("/", response_model=list[HistoriqueResponse])
def get_historiques(
    db: DatabaseSession,
    historique_repository: HistoriqueRepository,
) -> list[HistoriqueResponse]:
    return service.get_historiques(db, historique_repository)


@router.get("/colis/{colis_id}", response_model=list[HistoriqueResponse])
def get_historiques_by_colis(
    colis_id: int,
    db: DatabaseSession,
    historique_repository: HistoriqueRepository,
    colis_repository: ColisRepository,
) -> list[HistoriqueResponse]:
    return service.get_historiques_by_colis(
        db,
        colis_id,
        historique_repository,
        colis_repository,
    )


@router.get("/{historique_id}", response_model=HistoriqueResponse)
def get_historique(
    historique_id: int,
    db: DatabaseSession,
    historique_repository: HistoriqueRepository,
) -> HistoriqueResponse:
    return service.get_historique_by_id(
        db,
        historique_id,
        historique_repository,
    )


@router.put("/{historique_id}", response_model=HistoriqueResponse)
def update_historique(
    historique_id: int,
    data: HistoriqueUpdate,
    db: DatabaseSession,
    historique_repository: HistoriqueRepository,
    colis_repository: ColisRepository,
) -> HistoriqueResponse:
    return service.update_historique(
        db,
        historique_id,
        data,
        historique_repository,
        colis_repository,
    )


@router.delete(
    "/{historique_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_historique(
    historique_id: int,
    db: DatabaseSession,
    historique_repository: HistoriqueRepository,
) -> None:
    service.delete_historique(db, historique_id, historique_repository)
