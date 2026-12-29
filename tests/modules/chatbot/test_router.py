
from app.core.exceptions import ServiceUnavailableException
from app.modules.chatbot.dependencies import get_ai_client
from tests.fakes.fake_ai_client import FailingFakeAIClient
from app.core.rate_limiter import limiter
from app.modules.chatbot.models import ChatbotConversation, ChatbotMessage
from app.modules.users.dependencies import get_current_user
from app.modules.users.model import User, UserRole
import pytest
def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chatbot_without_tracking_number(client, fake_ai_client):
    response = client.post(
        "/chatbot/messages",
        json={
            "question": "Comment fonctionne le suivi des colis ?",
            "tracking_number": None,
        },
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Réponse de test SmartLogi."
    assert fake_ai_client.call_count == 1


def test_chatbot_with_unknown_tracking_number(client, fake_ai_client):
    response = client.post(
        "/chatbot/messages",
        json={
            "question": "Où se trouve mon colis ?",
            "tracking_number": "UNKNOWN-TEST-001",
        },
    )

    assert response.status_code == 404
    assert fake_ai_client.call_count == 0


def test_chatbot_rejects_empty_question(client, fake_ai_client):
    response = client.post(
        "/chatbot/messages",
        json={
            "question": "",
            "tracking_number": None,
        },
    )

    assert response.status_code == 422
    assert fake_ai_client.call_count == 0


def test_chatbot_rejects_question_over_500_characters(
    client,
    fake_ai_client,
):
    response = client.post(
        "/chatbot/messages",
        json={
            "question": "A" * 501,
            "tracking_number": None,
        },
    )

    assert response.status_code == 422
    assert fake_ai_client.call_count == 0
    
def test_chatbot_when_ai_service_is_unavailable(
    client,
    failing_ai_client,
):
    # Replace the normal fake AI client for this test.
    client.app.dependency_overrides[get_ai_client] = (
        lambda: failing_ai_client
    )

    response = client.post(
        "/chatbot/messages",
        json={
            "question": "Comment fonctionne SmartLogi ?",
            "tracking_number": None,
        },
    )

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "SERVICE_UNAVAILABLE"

def test_chatbot_rate_limit(client, fake_ai_client):
    # Reset rate-limit storage to isolate this test.
    limiter._storage.reset()

    payload = {
        "question": "Comment fonctionne SmartLogi ?",
        "tracking_number": None,
    }

    # The first 10 requests must be accepted.
    for _ in range(10):
        response = client.post(
            "/chatbot/messages",
            json=payload,
        )
        assert response.status_code == 200

    # The 11th request must be rejected.
    response = client.post(
        "/chatbot/messages",
        json=payload,
    )

    assert response.status_code == 429
    assert fake_ai_client.call_count == 10
def test_manager_can_access_chatbot_conversations(
    manager_client,
    db_session,
):
    conversation = ChatbotConversation(
        title="Suivi d'un colis",
        user_id=None,
    )
    db_session.add(conversation)
    db_session.flush()

    message = ChatbotMessage(
        conversation_id=conversation.id,
        role="user",
        content="Où se trouve mon colis ?",
    )
    db_session.add(message)
    db_session.flush()

    response = manager_client.get("/chatbot/conversations")

    assert response.status_code == 200

    conversations = response.json()
    assert len(conversations) == 1

    assert conversations[0]["title"] == "Suivi d'un colis"
    assert len(conversations[0]["messages"]) == 1
    assert conversations[0]["messages"][0]["role"] == "user"
    assert conversations[0]["messages"][0]["content"] == (
        "Où se trouve mon colis ?"
    )
    
@pytest.mark.parametrize(
    "role",
    [UserRole.CLIENT, UserRole.DELIVERY],
)
def test_non_manager_cannot_access_chatbot_conversations(
    client,
    role,
):
    user = User(
        id=100,
        email="test-user@example.com",
        hashed_password="not-used",
        role=role,
    )

    client.app.dependency_overrides[get_current_user] = lambda: user

    try:
        response = client.get("/chatbot/conversations")
    finally:
        client.app.dependency_overrides.pop(get_current_user, None)

    assert response.status_code == 403


def test_unauthenticated_user_cannot_access_chatbot_conversations(client):
    response = client.get("/chatbot/conversations")

    assert response.status_code == 401