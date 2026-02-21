"""Embedding-based retrieval service with in-memory vector store."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

import numpy as np

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class DocumentChunk:
    """Simple chunk representation for the vector store."""

    text: str
    source: str = "memory"


class RAGService:
    """RAG service using sentence-transformer embeddings and cosine retrieval."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._documents: list[DocumentChunk] = []
        self._matrix: np.ndarray | None = None
        self._embedder = None
        self._embedder_error = None

        try:
            from sentence_transformers import SentenceTransformer

            self._embedder = SentenceTransformer(self.settings.rag_embedding_model)
        except Exception as exc:  # pragma: no cover - dependency/runtime guard
            self._embedder_error = str(exc)
            logger.warning("RAG embedder unavailable; retrieval disabled")

    async def bootstrap(self) -> None:
        """Load initial corpus from a text file if configured."""
        path = self.settings.rag_bootstrap_file
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as handle:
                raw = handle.read()
        except OSError as exc:
            logger.warning("Unable to load RAG bootstrap file", extra={"error": str(exc)})
            return

        chunks = [block.strip() for block in raw.split("\n\n") if block.strip()]
        if not chunks:
            return

        await self.add_documents(chunks, source=path)

    async def add_documents(self, texts: list[str], source: str = "manual") -> None:
        """Embed and append documents to the in-memory store."""
        clean_texts = [text.strip() for text in texts if text and text.strip()]
        if not clean_texts:
            return

        self._documents.extend(DocumentChunk(text=t, source=source) for t in clean_texts)
        await self._rebuild_matrix()

    async def retrieve(self, query: str, top_k: int | None = None) -> list[str]:
        """Return top-k matching chunks for the query."""
        if not self.settings.rag_enabled:
            return []
        if not query.strip() or not self._documents or self._embedder is None:
            return []

        k = top_k or self.settings.rag_top_k
        query_vector = await self._encode_texts([query])
        if query_vector.size == 0 or self._matrix is None:
            return []

        scores = self._matrix @ query_vector[0]
        best_indices = np.argsort(scores)[::-1][:k]
        return [self._documents[idx].text for idx in best_indices if scores[idx] > 0.2]

    async def _rebuild_matrix(self) -> None:
        """Recompute normalized embedding matrix after document updates."""
        if self._embedder is None or not self._documents:
            self._matrix = None
            return

        texts = [doc.text for doc in self._documents]
        vectors = await self._encode_texts(texts)
        self._matrix = vectors

    async def _encode_texts(self, texts: list[str]) -> np.ndarray:
        """Encode texts and return L2-normalized embedding matrix."""
        if self._embedder is None:
            return np.empty((0, 0), dtype=np.float32)

        vectors = await asyncio.to_thread(
            self._embedder.encode,
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return vectors.astype(np.float32)
