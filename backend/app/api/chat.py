"""Chat API routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.security import get_current_subject
from app.models.schemas import ChatRequest, ChatResponse
from app.services.llm_service import LLMService, LLMServiceError
from app.services.memory_service import MemoryService
from app.services.rag_service import RAGService
from app.utils.prompt_builder import build_messages

logger = get_logger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])

settings = get_settings()
llm_service = LLMService()
memory_service = MemoryService()
rag_service = RAGService()


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    subject: str = Depends(get_current_subject),
) -> ChatResponse:
    """Generate an assistant response for the incoming user message."""
    conversation_id = memory_service.ensure_conversation(request.conversation_id)

    history = (
        memory_service.get_conversation_messages(conversation_id)
        if settings.memory_enabled
        else []
    )

    memory_snippets = (
        memory_service.retrieve_relevant_memory(conversation_id, request.message)
        if settings.memory_enabled
        else []
    )

    rag_snippets = []
    if settings.rag_enabled and request.use_rag:
        rag_snippets = await rag_service.retrieve(request.message)

    messages = build_messages(
        user_message=request.message,
        history=history,
        memory_snippets=memory_snippets,
        rag_snippets=rag_snippets,
    )

    try:
        reply = await llm_service.generate(
            messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )
    except LLMServiceError as exc:
        logger.error("LLM error", extra={"error": str(exc), "subject": subject})
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Model server error",
        ) from exc

    if settings.memory_enabled:
        memory_service.add_turn(
            conversation_id=conversation_id,
            user_message=request.message,
            assistant_message=reply,
        )

    return ChatResponse(response=reply)
