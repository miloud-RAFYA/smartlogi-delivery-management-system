from fastapi import APIRouter, status

from app.modules.livreurs import service
from app.modules.livreurs.dependencies import (
    DatabaseSession,
    LivreurRepository,
)
from app.modules.livreurs.schema import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)
from app.modules.zones.dependencies import ZoneRepository


router = APIRouter(prefix="/livreurs", tags=["Livreurs"])


@router.post(
    "/",
    response_model=LivreurResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_livreur(
    data: LivreurCreate,
    db: DatabaseSession,
    livreur_repository: LivreurRepository,
    zone_repository: ZoneRepository,
) -> LivreurResponse:
    return service.create_livreur(db, data, livreur_repository, zone_repository)


@router.get("/", response_model=list[LivreurResponse])
def get_livreurs(
    db: DatabaseSession,
    livreur_repository: LivreurRepository,
) -> list[LivreurResponse]:
    return service.get_livreurs(db, livreur_repository)


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_livreur(
    livreur_id: int,
    db: DatabaseSession,
    livreur_repository: LivreurRepository,
) -> LivreurResponse:
    return service.get_livreur_by_id(db, livreur_id, livreur_repository)


@router.put("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(
    livreur_id: int,
    data: LivreurUpdate,
    db: DatabaseSession,
    livreur_repository: LivreurRepository,
    zone_repository: ZoneRepository,
) -> LivreurResponse:
    return service.update_livreur(
        db,
        livreur_id,
        data,
        livreur_repository,
        zone_repository,
    )


@router.delete(
    "/{livreur_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_livreur(
    livreur_id: int,
    db: DatabaseSession,
    livreur_repository: LivreurRepository,
) -> None:
    service.delete_livreur(db, livreur_id, livreur_repository)
