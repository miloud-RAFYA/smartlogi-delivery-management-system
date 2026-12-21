from app.modules.livreurs.model import Livreur
from app.modules.livreurs.schema import (
    LivreurCreate,
    LivreurResponse,
    LivreurUpdate,
)


def livreur_create_to_model(data: LivreurCreate) -> Livreur:
    return Livreur(**data.model_dump())


def livreur_to_response(livreur: Livreur) -> LivreurResponse:
    return LivreurResponse.model_validate(livreur)


def update_livreur_model(livreur: Livreur, data: LivreurUpdate) -> Livreur:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(livreur, field, value)

    return livreur
