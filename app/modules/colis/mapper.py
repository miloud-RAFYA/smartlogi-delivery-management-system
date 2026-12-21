from app.modules.colis.model import Colis
from app.modules.colis.schema import ColisCreate, ColisResponse, ColisUpdate


def colis_create_to_model(data: ColisCreate) -> Colis:
    return Colis(**data.model_dump())


def colis_to_response(colis: Colis) -> ColisResponse:
    return ColisResponse.model_validate(colis)


def update_colis_model(colis: Colis, data: ColisUpdate) -> Colis:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(colis, field, value)

    return colis