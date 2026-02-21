"""Prompt construction utilities for JARVIS chat orchestration."""

from __future__ import annotations

from app.models.schemas import ChatMessage

SYSTEM_PROMPT = (
    "You are JARVIS, an elite AI assistant. "
    "Provide concise, accurate, actionable answers. "
    "When context is provided, ground your response in that context. "
    "If context is insufficient, clearly state assumptions."
)


def build_messages(
    user_message: str,
    history: list[ChatMessage],
    memory_snippets: list[str],
    rag_snippets: list[str],
) -> list[ChatMessage]:
    """Compose model-ready messages from history and retrieval context."""
    messages: list[ChatMessage] = [ChatMessage(role="system", content=SYSTEM_PROMPT)]

    if memory_snippets:
        memory_context = "\n".join(f"- {snippet}" for snippet in memory_snippets)
        messages.append(
            ChatMessage(
                role="system",
                content=f"Relevant prior conversation details:\n{memory_context}",
            )
        )

    if rag_snippets:
        rag_context = "\n".join(f"- {snippet}" for snippet in rag_snippets)
        messages.append(
            ChatMessage(
                role="system",
                content=f"Retrieved knowledge base context:\n{rag_context}",
            )
        )

    messages.extend(history)
    messages.append(ChatMessage(role="user", content=user_message))
    return messages
