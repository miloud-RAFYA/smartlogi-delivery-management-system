
import asyncio
import json
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from app.core.exceptions import NotFoundException
from app.modules.chatbot import service as chatbot_service
from app.modules.chatbot.schema import ChatMessageRequest
from app.modules.chatbot.service import process_chat_message
from tests.fakes.fake_ai_client import FakeAIClient


class FakePackageRepository:
    def __init__(self, package=None):
        self.package = package
        self.requested_tracking_number = None

    def get_by_tracking_number(self, db, tracking_number):
        self.requested_tracking_number = tracking_number
        return self.package


class FakeDatabaseSession:
    def __init__(self):
        self.commit_count = 0
        self.rollback_count = 0

    def commit(self):
        self.commit_count += 1

    def rollback(self):
        self.rollback_count += 1


class FakeConversationRepository:
    def __init__(self):
        self.conversation = None
        self.messages = []

    def create_conversation(self, db, title=None, user_id=None):
        self.conversation = SimpleNamespace(
            id=1,
            title=title,
            user_id=user_id,
        )
        return self.conversation

    def add_message(self, db, conversation_id, role, content):
        message = {
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
        }
        self.messages.append(message)
        return message


@pytest.fixture
def fake_persistence(monkeypatch):
    db = FakeDatabaseSession()
    repository = FakeConversationRepository()

    monkeypatch.setattr(
        chatbot_service,
        "ConversationRepository",
        lambda: repository,
    )

    return db, repository


def create_fake_package():
    return SimpleNamespace(
        id=1,
        tracking_number="SL-TEST-001",
        status="in_transit",
        destination_city="Marrakech",
        priority="normal",
        created_at=datetime(2026, 12, 28, tzinfo=timezone.utc),
        description="Confidential package description",
        delivery_proof="private-proof",
        client=SimpleNamespace(
            name="Private Client",
            email="private@example.com",
            phone="0600000000",
        ),
    )


def test_process_message_without_tracking_number(fake_persistence):
    db, conversation_repository = fake_persistence
    ai_client = FakeAIClient()
    package_repository = FakePackageRepository()

    request = ChatMessageRequest(
        question="Comment fonctionne le suivi des colis ?",
    )

    result = asyncio.run(
        process_chat_message(
            db=db,
            request=request,
            package_repository=package_repository,
            ai_client=ai_client,
        )
    )

    assert result.answer == "Réponse de test SmartLogi."
    assert ai_client.call_count == 1
    assert package_repository.requested_tracking_number is None

    user_message = json.loads(ai_client.messages[1]["content"])
    assert user_message["tracking_context"] is None

    assert len(conversation_repository.messages) == 2
    assert conversation_repository.messages[0]["role"] == "user"
    assert conversation_repository.messages[1]["role"] == "assistant"
    assert db.commit_count == 1
    assert db.rollback_count == 0


def test_process_message_with_existing_tracking_number(fake_persistence):
    db, conversation_repository = fake_persistence
    package = create_fake_package()
    package_repository = FakePackageRepository(package)
    ai_client = FakeAIClient()

    request = ChatMessageRequest(
        question="Où se trouve mon colis ?",
        tracking_number="SL-TEST-001",
    )

    result = asyncio.run(
        process_chat_message(
            db=db,
            request=request,
            package_repository=package_repository,
            ai_client=ai_client,
        )
    )

    assert result.answer == "Réponse de test SmartLogi."
    assert package_repository.requested_tracking_number == "SL-TEST-001"
    assert ai_client.call_count == 1

    user_message = json.loads(ai_client.messages[1]["content"])
    context = user_message["tracking_context"]

    assert context["tracking_number"] == "SL-TEST-001"
    assert context["status"] == "in_transit"
    assert context["destination_city"] == "Marrakech"

    assert len(conversation_repository.messages) == 2
    assert db.commit_count == 1


def test_personal_data_is_not_sent_to_ai(fake_persistence):
    db, _ = fake_persistence
    package = create_fake_package()
    package_repository = FakePackageRepository(package)
    ai_client = FakeAIClient()

    request = ChatMessageRequest(
        question="Quel est le statut de mon colis ?",
        tracking_number="SL-TEST-001",
    )

    asyncio.run(
        process_chat_message(
            db=db,
            request=request,
            package_repository=package_repository,
            ai_client=ai_client,
        )
    )

    sent_content = ai_client.messages[1]["content"]

    forbidden_values = [
        "Private Client",
        "private@example.com",
        "0600000000",
        "Confidential package description",
        "private-proof",
    ]

    for value in forbidden_values:
        assert value not in sent_content

    assert db.commit_count == 1


def test_unknown_tracking_number_does_not_call_ai():
    package_repository = FakePackageRepository(package=None)
    ai_client = FakeAIClient()

    request = ChatMessageRequest(
        question="Où se trouve mon colis ?",
        tracking_number="UNKNOWN-001",
    )

    with pytest.raises(NotFoundException):
        asyncio.run(
            process_chat_message(
                db=None,
                request=request,
                package_repository=package_repository,
                ai_client=ai_client,
            )
        )

    assert package_repository.requested_tracking_number == "UNKNOWN-001"
    assert ai_client.call_count == 0
