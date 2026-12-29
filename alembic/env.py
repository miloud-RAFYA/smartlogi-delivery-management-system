
import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine

from app.core.database import Base, engine

# Import all models to register them in Base.metadata
from app.modules.clients.model import Client
from app.modules.recipients.model import Recipient
from app.modules.deliveries.model import Delivery
from app.modules.zones.model import Zone
from app.modules.packages.model import Package
from app.modules.delivery_history.model import DeliveryHistory
from app.modules.users.model import User
# Chatbot models
from app.modules.chatbot.models import ChatbotConversation, ChatbotMessage
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

# Use a dedicated URL only when explicitly requested.
migration_url = os.getenv("ALEMBIC_DATABASE_URL")

migration_engine = (
    create_engine(migration_url, pool_pre_ping=True)
    if migration_url
    else engine
)


def run_migrations_offline() -> None:
    context.configure(
        url=str(migration_engine.url),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with migration_engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


try:
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        run_migrations_online()
finally:
    if migration_url:
        migration_engine.dispose()
