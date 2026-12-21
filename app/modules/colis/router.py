
from fastapi import APIRouter, status

from app.modules.colis import service
from app.modules.colis.dependencies import ColisRepository, DatabaseSession
from app.modules.colis.schema import ColisCreate, ColisResponse, ColisUpdate
from app.modules.clients.dependencies import ClientRepository
from app.modules.destinataires.dependencies import DestinataireRepository
from app.modules.livreurs.dependencies import LivreurRepository
from app.modules.zones.dependencies import ZoneRepository


router = APIRouter(prefix="/colis", tags=["Colis"])


@router.post(
    "/",
    response_model=ColisResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_colis(
    data: ColisCreate,
    db: DatabaseSession,
    colis_repository: ColisRepository,
    client_repository: ClientRepository,
    destinataire_repository: DestinataireRepository,
    zone_repository: ZoneRepository,
    livreur_repository: LivreurRepository,
) -> ColisResponse:
    return service.create_colis(
        db,
        data,
        colis_repository,
        client_repository,
        destinataire_repository,
        zone_repository,
        livreur_repository,
    )


@router.get("/", response_model=list[ColisResponse])
def get_colis(
    db: DatabaseSession,
    colis_repository: ColisRepository,
) -> list[ColisResponse]:
    return service.get_colis(db, colis_repository)


@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis_by_id(
    colis_id: int,
    db: DatabaseSession,
    colis_repository: ColisRepository,
) -> ColisResponse:
    return service.get_colis_by_id(db, colis_id, colis_repository)


@router.put("/{colis_id}", response_model=ColisResponse)
def update_colis(
    colis_id: int,
    data: ColisUpdate,
    db: DatabaseSession,
    colis_repository: ColisRepository,
    client_repository: ClientRepository,
    destinataire_repository: DestinataireRepository,
    zone_repository: ZoneRepository,
    livreur_repository: LivreurRepository,
) -> ColisResponse:
    return service.update_colis(
        db,
        colis_id,
        data,
        colis_repository,
        client_repository,
        destinataire_repository,
        zone_repository,
        livreur_repository,
    )


@router.delete(
    "/{colis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_colis(
    colis_id: int,
    db: DatabaseSession,
    colis_repository: ColisRepository,
) -> None:
    service.delete_colis(db, colis_id, colis_repository)
