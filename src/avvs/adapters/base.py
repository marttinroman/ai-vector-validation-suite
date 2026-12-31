"""Abstract base interface for pluggable vector retrieval adapters."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Literal

from pydantic import BaseModel, Field

RetrievalMode = Literal["dense", "bm25", "hybrid_rrf"]


class RetrievedChunk(BaseModel):
    """Normalized chunk returned by any vector store adapter."""

    chunk_id: str = Field(min_length=1)
    content: str
    score: float
    source_uri: str | None = None
    metadata: dict[str, object] = Field(default_factory=dict)


class VectorStoreAdapter(ABC):
    """Uniform retrieval contract for pgvector, QMD, Qdrant, Chroma, Milvus, and Pinecone."""

    name: str

    @abstractmethod
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        mode: RetrievalMode = "hybrid_rrf",
    ) -> list[RetrievedChunk]:
        """Return ordered top_k chunks for the given query and retrieval mode."""

    @abstractmethod
    def healthcheck(self) -> bool:
        """Return True if the backing vector store is reachable and ready."""
