
import httpx

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableException
from app.modules.chatbot.interfaces import AIClient


class GroqAIClient(AIClient):
    API_URL = "https://api.groq.com/openai/v1/chat/completions"

    async def send_message(
        self,
        messages: list[dict[str, str]],
    ) -> str:

        if not settings.GROQ_API_KEY:
            raise ServiceUnavailableException(
                "The AI service is not configured."
            )

        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": settings.GROQ_MODEL,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 700,
        }

        try:
            async with httpx.AsyncClient(
                timeout=settings.GROQ_TIMEOUT
            ) as client:
                response = await client.post(
                    self.API_URL,
                    headers=headers,
                    json=payload,
                )

                response.raise_for_status()
                result = response.json()

            answer = result["choices"][0]["message"]["content"]

            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("Empty AI response.")

            return answer.strip()

        except httpx.TimeoutException as exc:
            raise ServiceUnavailableException(
                "The AI service request timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise ServiceUnavailableException(
                "The AI service is currently unavailable."
            ) from exc

        except (
            httpx.HTTPError,
            ValueError,
            KeyError,
            IndexError,
            TypeError,
        ) as exc:
            raise ServiceUnavailableException(
                "The AI service returned an invalid response."
            ) from exc
