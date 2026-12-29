
from app.modules.chatbot.interfaces import AIClient


class FakeAIClient(AIClient):
    def __init__(self, response: str = "Réponse de test SmartLogi.") -> None:
        self.response = response
        self.messages: list[dict[str, str]] | None = None
        self.call_count = 0

    async def send_message(
        self,
        messages: list[dict[str, str]],
    ) -> str:
        self.messages = messages
        self.call_count += 1
        return self.response


class FailingFakeAIClient(AIClient):
    async def send_message(
        self,
        messages: list[dict[str, str]],
    ) -> str:
        from app.core.exceptions import ServiceUnavailableException

        raise ServiceUnavailableException(
            "The AI service is currently unavailable."
        )
