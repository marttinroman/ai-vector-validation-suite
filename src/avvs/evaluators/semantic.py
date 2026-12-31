"""Semantic and RAG faithfulness evaluation helpers."""

from __future__ import annotations

import json
import math
import uuid
from pathlib import Path
from typing import Protocol

import yaml
from pydantic import BaseModel, Field, ValidationError

from avvs.config import QualityThresholds
from avvs.schemas import CaseResult, GoldenDataset, MetricScore, GoldenCase


class SemanticScores(BaseModel):
    """Scores returned by a semantic or RAG judge provider."""

    semantic_similarity: float = Field(ge=0.0, le=1.0)
    source_faithfulness: float = Field(ge=0.0, le=1.0)
    answer_relevance: float = Field(ge=0.0, le=1.0)
    hallucination_count: int = Field(ge=0)


class SemanticProvider(Protocol):
    """Port for DeepEval, RAGAS, or deterministic test providers."""

    def score(
        self,
        case: GoldenCase,
        actual_answer: str,
        context_chunks: list[str],
    ) -> SemanticScores:
        """Return semantic scores for one evaluation case."""


class SemanticProviderTimeoutError(TimeoutError):
    """Raised when an external semantic provider exhausts its timeout."""


def _raise_validation_error(field: str, value: object, message: str) -> None:
    raise ValidationError.from_exception_data(
        "SemanticCaseValidation",
        [
            {
                "type": "value_error",
                "loc": (field,),
                "input": value,
                "ctx": {"error": ValueError(message)},
            }
        ],
    )


def cosine_similarity(left: list[float], right: list[float]) -> float:
    """Return cosine similarity, with deterministic zero-vector handling."""
    if len(left) != len(right):
        raise ValueError("Embedding vectors must have identical dimensions")

    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if left_norm == 0.0 or right_norm == 0.0:
        return 0.0

    dot_product = sum(left_value * right_value for left_value, right_value in zip(left, right))
    score = dot_product / (left_norm * right_norm)
    if not math.isfinite(score):
        return 0.0
    return min(1.0, max(-1.0, score))


def load_semantic_dataset(path: str | Path) -> GoldenDataset:
    """Load and validate a JSON or YAML semantic golden dataset."""
    dataset_path = Path(path)
    if not dataset_path.exists():
        raise FileNotFoundError(f"Golden dataset not found: {dataset_path}")

    if dataset_path.suffix.lower() == ".json":
        payload = json.loads(dataset_path.read_text())
    elif dataset_path.suffix.lower() in {".yaml", ".yml"}:
        payload = yaml.safe_load(dataset_path.read_text())
    else:
        raise ValueError("Golden dataset must use .json, .yaml, or .yml")

    return GoldenDataset.model_validate(payload)


def evaluate_semantic_case(
    case: GoldenCase,
    *,
    thresholds: QualityThresholds,
    provider: SemanticProvider,
) -> CaseResult:
    """Evaluate one semantic case and produce canonical metric diagnostics."""
    if not case.query.strip():
        _raise_validation_error("query", case.query, "query must not be empty")
    if not case.context_chunks:
        _raise_validation_error(
            "context_chunks",
            case.context_chunks,
            "context_chunks must contain at least one chunk",
        )
    if case.actual_answer is None or not case.actual_answer.strip():
        _raise_validation_error(
            "actual_answer",
            case.actual_answer,
            "actual_answer must not be empty",
        )

    try:
        scores = provider.score(
            case,
            case.actual_answer,
            case.context_chunks,
        )
    except (TimeoutError, SemanticProviderTimeoutError):
        return CaseResult(
            result_id=str(uuid.uuid4()),
            case_id=case.case_id,
            stage="semantic",
            passed=False,
            judge_skipped=False,
            failure_bucket="tool_timeout",
            latency_ms=0,
        )

    metric_definitions = (
        (
            "semantic_similarity",
            scores.semantic_similarity,
            thresholds.semantic_similarity,
            lambda value, threshold: value >= threshold,
        ),
        (
            "source_faithfulness",
            scores.source_faithfulness,
            thresholds.source_faithfulness,
            lambda value, threshold: value >= threshold,
        ),
        (
            "answer_relevance",
            scores.answer_relevance,
            thresholds.answer_relevance,
            lambda value, threshold: value >= threshold,
        ),
        (
            "hallucination_count",
            float(scores.hallucination_count),
            float(thresholds.max_hallucinations),
            lambda value, threshold: value <= threshold,
        ),
    )

    metrics = [
        MetricScore(
            metric_name=name,
            value=value,
            threshold=threshold,
            passed=comparator(value, threshold),
        )
        for name, value, threshold, comparator in metric_definitions
    ]
    passed = all(metric.passed for metric in metrics)
    return CaseResult(
        result_id=str(uuid.uuid4()),
        case_id=case.case_id,
        stage="semantic",
        passed=passed,
        judge_skipped=False,
        failure_bucket=None if passed else "prompt_drift",
        latency_ms=0,
        metrics=metrics,
    )
