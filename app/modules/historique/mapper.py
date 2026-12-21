from app.modules.historique.model import Historique
from app.modules.historique.schema import (
    HistoriqueCreate,
    HistoriqueResponse,
    HistoriqueUpdate,
)


def historique_create_to_model(data: HistoriqueCreate) -> Historique:
    return Historique(**data.model_dump())


def historique_to_response(historique: Historique) -> HistoriqueResponse:
    return HistoriqueResponse.model_validate(historique)


def update_historique_model(
    historique: Historique,
    data: HistoriqueUpdate,
) -> Historique:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(historique, field, value)

    return historique
