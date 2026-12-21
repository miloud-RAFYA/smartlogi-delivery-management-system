
from logging.config import fileConfig

from alembic import context

from app.core.database import Base, engine
from app.modules.clients.model import Client
from app.modules.destinataires.model import Destinataire
from app.modules.colis.model import Colis
from app.modules.historique.model import Historique
from app.modules.livreurs.model import Livreur
from app.modules.zones.model import Zone


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Métadonnées des modèles SQLAlchemy
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=str(engine.url),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
