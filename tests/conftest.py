
import os
from collections.abc import Generator
from app.modules.chatbot.models import ChatbotConversation, ChatbotMessage
import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

load_dotenv()

from app.core.database import Base, get_db
from app.main import app
from app.modules.chatbot.dependencies import get_ai_client
from tests.fakes.fake_ai_client import FakeAIClient
from app.modules.users.dependencies import get_current_user

# Register all models in Base.metadata.
from app.modules.clients.model import Client
from app.modules.recipients.model import Recipient
from app.modules.deliveries.model import Delivery
from app.modules.zones.model import Zone
from app.modules.packages.model import Package
from app.modules.delivery_history.model import DeliveryHistory
from app.modules.users.model import User, UserRole

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is not configured.")

database_name = make_url(TEST_DATABASE_URL).database

if database_name != "smartlogi_test":
    raise RuntimeError(
        "Tests must use the dedicated smartlogi_test database."
    )

test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(
    bind=None,
    autoflush=False,
    autocommit=False,
    join_transaction_mode="create_savepoint",
)


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    connection = test_engine.connect()
    transaction = connection.begin()

    session = TestingSessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def fake_ai_client() -> FakeAIClient:
    return FakeAIClient()


@pytest.fixture
def client(
    db_session: Session,
    fake_ai_client: FakeAIClient,
) -> Generator[TestClient, None, None]:

    def override_get_db():
        yield db_session

    previous_overrides = app.dependency_overrides.copy()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_ai_client] = lambda: fake_ai_client

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)
 
@pytest.fixture
def manager_client(
    client: TestClient,
) -> Generator[TestClient, None, None]:

    manager = User(
        id=1,
        email="manager@example.com",
        hashed_password="not-used",
        role=UserRole.MANAGER,
    )

    previous_override = app.dependency_overrides.get(get_current_user)

    app.dependency_overrides[get_current_user] = lambda: manager

    try:
        yield client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_current_user, None)
        else:
            app.dependency_overrides[get_current_user] = previous_override       

@pytest.fixture(scope="session", autouse=True)
def check_test_database() -> Generator[None, None, None]:
    try:
        with test_engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        yield
    finally:
        test_engine.dispose()

@pytest.fixture
def failing_ai_client():
    from tests.fakes.fake_ai_client import FailingFakeAIClient

    return FailingFakeAIClient()