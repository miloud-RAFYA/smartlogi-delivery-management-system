
from sqlalchemy.orm import Session

from app.modules.destinataires.interfaces import (
    DestinataireRepositoryInterface,
)
from app.modules.clients.interfaces import (
    ClientRepositoryInterface,
)

from app.modules.destinataires.mapper import (
    destinataire_create_to_model,
    destinataire_to_response,
    update_destinataire_model,
)

from app.modules.destinataires.schema import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse,
)

from app.core.exceptions import (
    NotFoundException,
    BusinessRuleException,
)


def create_destinataire(
    db: Session,
    destinataire_data: DestinataireCreate,
    destinataire_repository: DestinataireRepositoryInterface,
    client_repository: ClientRepositoryInterface,
) -> DestinataireResponse:

    # 1. Vérifier que le client existe
    client = client_repository.get_by_id(
        db,
        destinataire_data.client_id,
    )

    if client is None:
        raise NotFoundException(
            "Client",
            destinataire_data.client_id,
        )

    # 2. Conversion Schema -> Model
    new_destinataire = destinataire_create_to_model(
        destinataire_data
    )

    # 3. Enregistrer dans la base de données
    created_destinataire = destinataire_repository.create(
        db,
        new_destinataire,
    )

    # 4. Conversion Model -> Response Schema
    return destinataire_to_response(created_destinataire)


def get_destinataire_by_id(
    db: Session,
    destinataire_id: int,
    destinataire_repository: DestinataireRepositoryInterface,
) -> DestinataireResponse | None:

    destinataire = destinataire_repository.get_by_id(
        db,
        destinataire_id,
    )

    if destinataire is None:
        return None

    return destinataire_to_response(destinataire)


def get_destinataires(
    db: Session,
    destinataire_repository: DestinataireRepositoryInterface,
) -> list[DestinataireResponse]:

    destinataires = destinataire_repository.get_all(db)

    return [
        destinataire_to_response(destinataire)
        for destinataire in destinataires
    ]


def get_destinataires_by_client(
    db: Session,
    client_id: int,
    destinataire_repository: DestinataireRepositoryInterface,
    client_repository: ClientRepositoryInterface,
) -> list[DestinataireResponse]:

    # Vérifier que le client existe
    client = client_repository.get_by_id(db, client_id)

    if client is None:
        raise NotFoundException("Client", client_id)

    destinataires = destinataire_repository.get_by_client_id(
        db,
        client_id,
    )

    return [
        destinataire_to_response(destinataire)
        for destinataire in destinataires
    ]


def update_destinataire(
    db: Session,
    destinataire_id: int,
    destinataire_data: DestinataireUpdate,
    destinataire_repository: DestinataireRepositoryInterface,
    client_repository: ClientRepositoryInterface,
) -> DestinataireResponse | None:

    # 1. Récupérer le destinataire
    destinataire = destinataire_repository.get_by_id(
        db,
        destinataire_id,
    )

    if destinataire is None:
        return None

    # 2. Récupérer uniquement les champs envoyés
    update_data = destinataire_data.model_dump(
        exclude_unset=True
    )

    # 3. Vérifier les valeurs nulles
    for field, value in update_data.items():
        if value is None:
            raise BusinessRuleException(
                f"Le champ {field} ne peut pas être null."
            )

    # 4. Vérifier le nouveau client si client_id est modifié
    if "client_id" in update_data:
        client = client_repository.get_by_id(
            db,
            update_data["client_id"],
        )

        if client is None:
            raise NotFoundException(
                "Client",
                update_data["client_id"],
            )

    # 5. Mise à jour du modèle avec le Mapper
    update_destinataire_model(
        destinataire,
        destinataire_data,
    )

    # 6. Enregistrer les modifications
    updated_destinataire = destinataire_repository.update(
        db,
        destinataire,
    )

    # 7. Conversion Model -> Response Schema
    return destinataire_to_response(updated_destinataire)


def delete_destinataire(
    db: Session,
    destinataire_id: int,
    destinataire_repository: DestinataireRepositoryInterface,
) -> bool:

    # 1. Récupérer le destinataire
    destinataire = destinataire_repository.get_by_id(
        db,
        destinataire_id,
    )

    if destinataire is None:
        return False

    # 2. Supprimer le destinataire
    destinataire_repository.delete(
        db,
        destinataire,
    )

    return True
