"""Multi-environment configuration and default quality-gate thresholds for AVVS."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class QualityThresholds(BaseModel):
    """Default CI-blocking semantic and grounding thresholds (from README / SRS)."""

    semantic_similarity: float = Field(default=0.85, ge=0.0, le=1.0)
    source_faithfulness: float = Field(default=0.90, ge=0.0, le=1.0)
    answer_relevance: float = Field(default=0.88, ge=0.0, le=1.0)
    max_hallucinations: int = Field(default=0, ge=0)
    judge_agreement_min: float = Field(default=0.85, ge=0.0, le=1.0)


class AVVSSettings(BaseSettings):
    """Environment-driven configuration for local, CI, and staging evaluation runs."""

    model_config = SettingsConfigDict(
        env_prefix="AVVS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: Literal["local", "ci", "staging"] = "local"
    vector_adapter: Literal["pgvector", "qmd", "qdrant", "chroma", "milvus", "pinecone"] = (
        "pgvector"
    )
    target_endpoint: str = "http://localhost:8000"

    # Optional self-hosted observability endpoints (graceful skip when unset)
    otel_exporter_endpoint: str | None = None
    langfuse_host: str | None = None
    phoenix_endpoint: str | None = None

    # Execution & cost-control defaults
    fail_fast_on_deterministic: bool = True
    task_timeout_seconds: int = Field(default=30, ge=1)
    redteam_max_turns: int = Field(default=3, ge=1, le=10)
    pr_golden_max_cases: int = Field(default=50, ge=1)
    consistency_k: int = Field(default=3, ge=1)

    thresholds: QualityThresholds = Field(default_factory=QualityThresholds)


def get_settings() -> AVVSSettings:
    """Return validated settings loaded from environment variables and optional .env."""
    return AVVSSettings()
