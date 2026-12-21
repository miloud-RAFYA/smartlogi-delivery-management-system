from collections.abc import Iterator
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.core.database import get_db
from app.main import app
from app.modules.clients.dependencies import get_client_repository
from app.modules.colis.dependencies import get_colis_repository
from app.modules.destinataires.dependencies import get_destinataire_repository
from app.modules.historique.dependencies import get_historique_repository
from app.modules.livreurs.dependencies import get_livreur_repository
from app.modules.zones.dependencies import get_zone_repository


@pytest.fixture
def api_client() -> Iterator[tuple[TestClient, dict[str, Mock]]]:
    repositories = {
        "clients": Mock(),
        "destinataires": Mock(),
        "zones": Mock(),
        "livreurs": Mock(),
        "colis": Mock(),
        "historique": Mock(),
    }

    repositories["clients"].get_by_id.return_value = None
    repositories["clients"].get_all.return_value = []
    repositories["destinataires"].get_by_id.return_value = None
    repositories["destinataires"].get_all.return_value = []
    repositories["destinataires"].get_by_client_id.return_value = []
    repositories["zones"].get_by_id.return_value = None
    repositories["zones"].get_by_code.return_value = None
    repositories["zones"].get_all.return_value = []
    repositories["zones"].get_all_active.return_value = []
    repositories["livreurs"].get_by_id.return_value = None
    repositories["livreurs"].get_all.return_value = []
    repositories["colis"].get_by_id.return_value = None
    repositories["colis"].get_by_numero.return_value = None
    repositories["colis"].get_all.return_value = []
    repositories["historique"].get_by_id.return_value = None
    repositories["historique"].get_all.return_value = []
    repositories["historique"].get_by_colis_id.return_value = []

    providers = {
        get_client_repository: repositories["clients"],
        get_destinataire_repository: repositories["destinataires"],
        get_zone_repository: repositories["zones"],
        get_livreur_repository: repositories["livreurs"],
        get_colis_repository: repositories["colis"],
        get_historique_repository: repositories["historique"],
    }
    previous_overrides = app.dependency_overrides.copy()

    def override_get_db() -> None:
        return None

    app.dependency_overrides[get_db] = override_get_db
    for provider, repository in providers.items():
        app.dependency_overrides[provider] = (
            lambda repository=repository: repository
        )

    try:
        with TestClient(app, raise_server_exceptions=False) as test_client:
            yield test_client, repositories
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)
