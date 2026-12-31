"""Canonical Pydantic v2 data contracts mirroring SRS ERD and OpenAPI 3.0.3 spec."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field

DatasetType = Literal["ir", "regression", "calibration", "redteam"]
RunTier = Literal["pr_gate", "nightly"]
EvalStage = Literal["deterministic", "semantic", "adversarial"]
FailureBucket = Literal[
    "retrieval_miss",
    "prompt_drift",
    "schema_violation",
    "security_bypass",
    "tool_timeout",
]


class GoldenCase(BaseModel):
    """Single versioned evaluation case inside a golden dataset."""

    case_id: str = Field(min_length=1)
    query: str = Field(min_length=1)
    expected_chunk_ids: list[str] = Field(default_factory=list)
    expected_answer: str | None = None
    context_chunks: list[str] = Field(default_factory=list)
    actual_answer: str | None = None
    owasp_category: str | None = None


class GoldenDataset(BaseModel):
    """Versioned golden dataset collection stored in source control."""

    dataset_id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    dataset_type: DatasetType
    corpus_hash: str | None = None
    cases: list[GoldenCase] = Field(default_factory=list)


class MetricScore(BaseModel):
    """Single metric evaluation result compared against a threshold."""

    metric_name: str = Field(min_length=1)
    value: float
    threshold: float | None = None
    passed: bool


class TrajectoryStep(BaseModel):
    """Single tool-call step within an agent execution trace."""

    step_index: int = Field(ge=0)
    tool_name: str = Field(min_length=1)
    schema_valid: bool
    loop_detected: bool = False
    latency_ms: int = Field(ge=0)


class CaseResult(BaseModel):
    """Per-case evaluation outcome produced by deterministic, semantic, or red-team stages."""

    result_id: str = Field(min_length=1)
    case_id: str = Field(min_length=1)
    stage: EvalStage
    passed: bool
    judge_skipped: bool = False
    failure_bucket: FailureBucket | None = None
    latency_ms: int = Field(ge=0)
    metrics: list[MetricScore] = Field(default_factory=list)
    trajectory: list[TrajectoryStep] = Field(default_factory=list)


class Scorecard(BaseModel):
    """Stakeholder-facing summary KPIs emitted after every CI run."""

    grounded_pass_rate: float = Field(ge=0.0, le=1.0)
    hallucination_rate: float = Field(ge=0.0, le=1.0)
    trajectory_accuracy: float | None = Field(default=None, ge=0.0, le=1.0)
    p95_latency_ms: float = Field(ge=0.0)
    cost_per_task_usd: float = Field(ge=0.0)
    asr_delta: float | None = None


class TriageCluster(BaseModel):
    """Grouped failure cluster linking related regressions to a root-cause bucket."""

    bucket: FailureBucket
    case_count: int = Field(ge=0)
    case_ids: list[str] = Field(default_factory=list)
    root_cause_summary: str = Field(min_length=1)


class EvalRun(BaseModel):
    """Top-level record representing a single local or CI evaluation execution."""

    run_id: str = Field(min_length=1)
    dataset_id: str = Field(min_length=1)
    tier: RunTier
    git_sha: str | None = None
    guardrails_enabled: bool = False
    total_tokens: int = Field(default=0, ge=0)
    total_cost_usd: float = Field(default=0.0, ge=0.0)
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    results: list[CaseResult] = Field(default_factory=list)
    scorecard: Scorecard | None = None
    triage_clusters: list[TriageCluster] = Field(default_factory=list)
