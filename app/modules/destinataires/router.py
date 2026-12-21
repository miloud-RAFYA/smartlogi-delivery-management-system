
from fastapi import APIRouter, HTTPException, status

from app.modules.destinataires.schema import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse,
)

from app.modules.destinataires.dependencies import (
    DatabaseSession,
    DestinataireRepository,
)

from app.modules.clients.dependencies import (
    ClientRepository,
)

from app.modules.destinataires import service


router = APIRouter(
    prefix="/destinataires",
    tags=["Destinataires"],
)


@router.post(
    "/",
    response_model=DestinataireResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_destinataire(
    data: DestinataireCreate,
    db: DatabaseSession,
    destinataire_repository: DestinataireRepository,
    client_repository: ClientRepository,
):
    return service.create_destinataire(
        db,
        data,
        destinataire_repository,
        client_repository,
    )


@router.get(
    "/",
    response_model=list[DestinataireResponse],
)
def get_destinataires(
    db: DatabaseSession,
    destinataire_repository: DestinataireRepository,
):
    return service.get_destinataires(
        db,
        destinataire_repository,
    )


@router.get(
    "/{destinataire_id}",
    response_model=DestinataireResponse,
)
def get_destinataire_by_id(
    destinataire_id: int,
    db: DatabaseSession,
    destinataire_repository: DestinataireRepository,
):
    result = service.get_destinataire_by_id(
        db,
        destinataire_id,
        destinataire_repository,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Destinataire introuvable",
        )

    return result


@router.get(
    "/client/{client_id}",
    response_model=list[DestinataireResponse],
)
def get_destinataires_by_client(
    client_id: int,
    db: DatabaseSession,
    destinataire_repository: DestinataireRepository,
    client_repository: ClientRepository,
):
    return service.get_destinataires_by_client(
        db,
        client_id,
        destinataire_repository,
        client_repository,
    )


@router.put(
    "/{destinataire_id}",
    response_model=DestinataireResponse,
)
def update_destinataire(
    destinataire_id: int,
    data: DestinataireUpdate,
    db: DatabaseSession,
    destinataire_repository: DestinataireRepository,
    client_repository: ClientRepository,
):
    result = service.update_destinataire(
        db,
        destinataire_id,
        data,
        destinataire_repository,
        client_repository,
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Destinataire introuvable",
        )

    return result


@router.delete(
    "/{destinataire_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_destinataire(
    destinataire_id: int,
    db: DatabaseSession,
    destinataire_repository: DestinataireRepository,
):
    deleted = service.delete_destinataire(
        db,
        destinataire_id,
        destinataire_repository,
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Destinataire introuvable",
        )
