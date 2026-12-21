
from app.modules.destinataires.model import Destinataire
from app.modules.destinataires.schema import (
    DestinataireCreate,
    DestinataireUpdate,
    DestinataireResponse,
)


def destinataire_create_to_model(
    data: DestinataireCreate,
) -> Destinataire:
    return Destinataire(**data.model_dump())


def destinataire_to_response(
    destinataire: Destinataire,
) -> DestinataireResponse:
    return DestinataireResponse.model_validate(destinataire)


def update_destinataire_model(
    destinataire: Destinataire,
    data: DestinataireUpdate,
) -> Destinataire:

    update_data = data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(destinataire, field, value)

    return destinataire
