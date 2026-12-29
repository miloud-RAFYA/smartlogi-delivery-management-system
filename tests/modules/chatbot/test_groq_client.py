
import asyncio

import httpx
import pytest

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableException
from app.modules.chatbot.groq_client import GroqAIClient


class FakeResponse:
    def __init__(self, data: dict, status_code: int = 200):
        self.data = data
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            request = httpx.Request(
                "POST",
                "https://api.groq.com/openai/v1/chat/completions",
            )
            response = httpx.Response(
                self.status_code,
                request=request,
            )
            raise httpx.HTTPStatusError(
                "HTTP error",
                request=request,
                response=response,
            )

    def json(self):
        return self.data


class FakeAsyncHTTPClient:
    def __init__(self, response=None, error=None, **kwargs):
        self.response = response
        self.error = error
        self.kwargs = kwargs
        self.request_data = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        return None

    async def post(self, url, headers, json):
        self.request_data = {
            "url": url,
            "headers": headers,
            "json": json,
        }

        if self.error:
            raise self.error

        return self.response


def test_groq_client_success(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "fake-api-key")

    fake_client = FakeAsyncHTTPClient(
        response=FakeResponse(
            {
                "choices": [
                    {
                        "message": {
                            "content": "Bonjour, bienvenue sur SmartLogi."
                        }
                    }
                ]
            }
        )
    )

    monkeypatch.setattr(
        "app.modules.chatbot.groq_client.httpx.AsyncClient",
        lambda **kwargs: fake_client,
    )

    messages = [{"role": "user", "content": "Bonjour"}]

    result = asyncio.run(
        GroqAIClient().send_message(messages)
    )

    assert result == "Bonjour, bienvenue sur SmartLogi."
    assert fake_client.request_data["json"]["messages"] == messages
    assert fake_client.request_data["headers"]["Authorization"] == (
        "Bearer fake-api-key"
    )


def test_groq_client_without_api_key(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "")

    with pytest.raises(ServiceUnavailableException):
        asyncio.run(
            GroqAIClient().send_message(
                [{"role": "user", "content": "Bonjour"}]
            )
        )


def test_groq_client_timeout(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "fake-api-key")

    fake_client = FakeAsyncHTTPClient(
        error=httpx.TimeoutException("Request timeout")
    )

    monkeypatch.setattr(
        "app.modules.chatbot.groq_client.httpx.AsyncClient",
        lambda **kwargs: fake_client,
    )

    with pytest.raises(ServiceUnavailableException):
        asyncio.run(
            GroqAIClient().send_message(
                [{"role": "user", "content": "Bonjour"}]
            )
        )


def test_groq_client_http_error(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "fake-api-key")

    fake_client = FakeAsyncHTTPClient(
        response=FakeResponse({}, status_code=503)
    )

    monkeypatch.setattr(
        "app.modules.chatbot.groq_client.httpx.AsyncClient",
        lambda **kwargs: fake_client,
    )

    with pytest.raises(ServiceUnavailableException):
        asyncio.run(
            GroqAIClient().send_message(
                [{"role": "user", "content": "Bonjour"}]
            )
        )


def test_groq_client_invalid_response(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "fake-api-key")

    fake_client = FakeAsyncHTTPClient(
        response=FakeResponse({})
    )

    monkeypatch.setattr(
        "app.modules.chatbot.groq_client.httpx.AsyncClient",
        lambda **kwargs: fake_client,
    )

    with pytest.raises(ServiceUnavailableException):
        asyncio.run(
            GroqAIClient().send_message(
                [{"role": "user", "content": "Bonjour"}]
            )
        )


def test_groq_client_empty_response(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "fake-api-key")

    fake_client = FakeAsyncHTTPClient(
        response=FakeResponse(
            {
                "choices": [
                    {
                        "message": {
                            "content": "   "
                        }
                    }
                ]
            }
        )
    )

    monkeypatch.setattr(
        "app.modules.chatbot.groq_client.httpx.AsyncClient",
        lambda **kwargs: fake_client,
    )

    with pytest.raises(ServiceUnavailableException):
        asyncio.run(
            GroqAIClient().send_message(
                [{"role": "user", "content": "Bonjour"}]
            )
        )
