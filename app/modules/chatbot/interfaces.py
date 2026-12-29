
from abc import ABC, abstractmethod


class AIClient(ABC):
    """
    Abstract interface for AI providers.

    This allows us to replace Groq with a fake AI client
    during automated tests.
    """

    @abstractmethod
    async def send_message(
        self,
        messages: list[dict[str, str]],
    ) -> str:
        """Send messages to an AI provider and return its response."""
        raise NotImplementedError
