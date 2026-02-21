"""Service for calling an OpenAI-compatible vLLM endpoint."""

from __future__ import annotations

from typing import Sequence

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger
from app.models.schemas import ChatMessage

logger = get_logger(__name__)


class LLMServiceError(RuntimeError):
    """Raised when the model server request or response is invalid."""


class LLMService:
    """Thin client for chat completions."""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def generate(
        self,
        messages: Sequence[ChatMessage],
        *,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        """Generate a response from the configured model server."""
        endpoint = f"{self.settings.llm_base_url.rstrip('/')}/chat/completions"
        payload = {
            "model": self.settings.llm_model,
            "messages": [m.model_dump() for m in messages],
            "max_tokens": max_tokens or self.settings.llm_max_tokens,
            "temperature": (
                self.settings.llm_temperature if temperature is None else temperature
            ),
        }
        headers = {
            "Authorization": f"Bearer {self.settings.llm_api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.settings.llm_timeout_seconds) as client:
                response = await client.post(endpoint, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPError as exc:
            logger.exception("Model request failed", extra={"endpoint": endpoint})
            raise LLMServiceError("Unable to reach model server") from exc

        try:
            content = data["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise TypeError("Empty model content")
            return content
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMServiceError("Invalid model response format") from exc
