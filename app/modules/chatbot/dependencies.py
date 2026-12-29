
from typing import Annotated

from fastapi import Depends

from app.modules.chatbot.groq_client import GroqAIClient
from app.modules.chatbot.interfaces import AIClient


def get_ai_client() -> AIClient:
    return GroqAIClient()


ChatbotAIClient = Annotated[
    AIClient,
    Depends(get_ai_client),
]
