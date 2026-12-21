from collections.abc import Iterator
from os import environ
from typing import TYPE_CHECKING
from uuid import uuid4

import pytest
from sqlalchemy import Connection, Engine, create_engine, text
from sqlalchemy.engine import URL, make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema, DropSchema

from app.core.database import Base, DATABASE_URL, get_db
from app.modules.clients.model import Client
from app.modules.colis.model import Colis
from app.modules.destinataires.model import Destinataire
from app.modules.historique.model import Historique
from app.modules.livreurs.model import Livreur
from app.modules.zones.model import Zone

if TYPE_CHECKING:
    from fastapi.testclient import TestClient


def _validated_test_database_url() -> URL:
    configured_test_url = environ.get("TEST_DATABASE_URL")
    if not configured_test_url or not configured_test_url.strip():
        raise RuntimeError(
            "TEST_DATABASE_URL is required; refusing to run tests."
        )

    try:
        test_url = make_url(configured_test_url)
        application_url = make_url(DATABASE_URL)
    except ArgumentError as error:
        raise RuntimeError("A database URL is invalid.") from error

    if test_url.get_backend_name() != "postgresql":
        raise RuntimeError("TEST_DATABASE_URL must point to PostgreSQL.")

    test_database = test_url.database
    application_database = application_url.database
    if not test_database or "test" not in test_database.casefold():
        raise RuntimeError(
            "The TEST_DATABASE_URL database name must contain 'test'."
        )

    if (
        application_database is not None
        and test_database.casefold() == application_database.casefold()
    ):
        raise RuntimeError(
            "TEST_DATABASE_URL must use a database distinct from DATABASE_URL."
        )

    return test_url


try:
    TEST_DATABASE_URL = _validated_test_database_url()
except RuntimeError as error:
    pytest.exit(str(error), returncode=4)


@pytest.fixture(scope="session")
def test_engine() -> Iterator[Engine]:
    engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    schema_name = f"smartlogi_test_{uuid4().hex}"
    schema_created = False

    try:
        with engine.connect() as connection:
            actual_database = connection.scalar(text("SELECT current_database()"))
            if actual_database != TEST_DATABASE_URL.database:
                raise RuntimeError(
                    "The PostgreSQL server connected to a different database "
                    "than TEST_DATABASE_URL specifies."
                )

        with engine.begin() as connection:
            connection.execute(CreateSchema(schema_name))
        schema_created = True

        schema_engine = engine.execution_options(
            schema_translate_map={None: schema_name},
        )
        Base.metadata.create_all(schema_engine)
        yield schema_engine
    finally:
        if schema_created:
            with engine.begin() as connection:
                connection.execute(DropSchema(schema_name, cascade=True))
        engine.dispose()


@pytest.fixture
def test_connection(test_engine: Engine) -> Iterator[Connection]:
    connection = test_engine.connect()
    transaction = connection.begin()

    try:
        yield connection
    finally:
        if transaction.is_active:
            transaction.rollback()
        connection.close()


@pytest.fixture
def db_session(test_connection: Connection) -> Iterator[Session]:
    session = Session(
        bind=test_connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session: Session) -> Iterator["TestClient"]:
    from fastapi.testclient import TestClient

    from app.main import app

    def override_get_db() -> Iterator[Session]:
        yield db_session

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app, raise_server_exceptions=False) as test_client:
            yield test_client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override