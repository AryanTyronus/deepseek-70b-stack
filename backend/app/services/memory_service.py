"""Conversation memory service with relevance search."""

from __future__ import annotations

import math
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4

from app.core.config import get_settings
from app.models.schemas import ChatMessage

TOKEN_RE = re.compile(r"[a-zA-Z0-9]{2,}")


@dataclass
class MemoryItem:
    """Single memory turn for retrieval and replay."""

    role: str
    content: str
    created_at: datetime


class MemoryService:
    """Stores chat history and surfaces relevant prior context."""

    def __init__(self) -> None:
        settings = get_settings()
        self._history_limit = settings.memory_history_limit
        self._retrieval_limit = settings.memory_retrieval_limit
        self._conversations: dict[str, list[MemoryItem]] = defaultdict(list)

    @staticmethod
    def ensure_conversation(conversation_id: str | None) -> str:
        """Return existing conversation id or create a new one."""
        return conversation_id or str(uuid4())

    def add_turn(self, conversation_id: str, user_message: str, assistant_message: str) -> None:
        """Append user and assistant turns to memory."""
        turns = self._conversations[conversation_id]
        now = datetime.now(timezone.utc)
        turns.append(MemoryItem(role="user", content=user_message, created_at=now))
        turns.append(MemoryItem(role="assistant", content=assistant_message, created_at=now))

        max_items = self._history_limit * 2
        if len(turns) > max_items:
            self._conversations[conversation_id] = turns[-max_items:]

    def get_conversation_messages(self, conversation_id: str) -> list[ChatMessage]:
        """Return chronological history as chat messages."""
        items = self._conversations.get(conversation_id, [])
        return [ChatMessage(role=item.role, content=item.content) for item in items]

    def retrieve_relevant_memory(self, conversation_id: str, query: str) -> list[str]:
        """Return top matching prior snippets for the current query."""
        items = self._conversations.get(conversation_id, [])
        if not items:
            return []

        scored = sorted(
            ((self._score(query, item.content), item.content) for item in items),
            key=lambda row: row[0],
            reverse=True,
        )
        return [text for score, text in scored[: self._retrieval_limit] if score > 0]

    @staticmethod
    def _score(query: str, candidate: str) -> float:
        """Token overlap score with mild length normalization."""
        q_tokens = TOKEN_RE.findall(query.lower())
        c_tokens = TOKEN_RE.findall(candidate.lower())
        if not q_tokens or not c_tokens:
            return 0.0

        q_set = set(q_tokens)
        c_set = set(c_tokens)
        overlap = len(q_set.intersection(c_set))
        if overlap == 0:
            return 0.0

        denom = math.sqrt(len(q_set) * len(c_set))
        return overlap / denom
