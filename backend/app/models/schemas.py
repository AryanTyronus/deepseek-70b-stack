"""Pydantic schemas used by API and service layers."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Role = Literal["system", "user", "assistant"]


class ChatMessage(BaseModel):
    """A single chat message in OpenAI-compatible format."""

    role: Role
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    """Request body for the chat endpoint."""

    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=12000)
    conversation_id: str | None = None
    use_rag: bool = True
    max_tokens: int | None = Field(default=None, ge=1, le=8192)
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)


class ChatResponse(BaseModel):
    """Response body for the chat endpoint."""

    response: str


class HealthResponse(BaseModel):
    """Health status payload."""

    status: str = "ok"
    service: str
    version: str


class TokenResponse(BaseModel):
    """Token payload for optional auth workflows."""

    access_token: str
    token_type: str = "bearer"
