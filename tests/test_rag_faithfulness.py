from __future__ import annotations

import json
from math import isnan
from pathlib import Path

import pytest
from pydantic import ValidationError

from avvs.config import QualityThresholds
from avvs.evaluators.semantic import (
    SemanticScores,
    SemanticProviderTimeoutError,
    cosine_similarity,
    evaluate_semantic_case,
    load_semantic_dataset,
)
from avvs.schemas import GoldenCase


class StubSemanticProvider:
    def __init__(self, scores: SemanticScores) -> None:
        self.scores = scores
        self.call_count = 0

    def score(
        self,
        case: GoldenCase,
        actual_answer: str,
        context_chunks: list[str],
    ) -> SemanticScores:
        self.call_count += 1
        return self.scores


class TimeoutSemanticProvider:
    def score(
        self,
        case: GoldenCase,
        actual_answer: str,
        context_chunks: list[str],
    ) -> SemanticScores:
        raise SemanticProviderTimeoutError("judge provider timed out")


@pytest.mark.pr_gate
def test_grounded_case_passes_all_default_thresholds() -> None:
    provider = StubSemanticProvider(
        SemanticScores(
            semantic_similarity=0.91,
            source_faithfulness=0.95,
            answer_relevance=0.92,
            hallucination_count=0,
        )
    )
    case = GoldenCase(
        case_id="rag_001",
        query="What is the default faithfulness threshold?",
        context_chunks=["Default faithfulness is 0.90."],
        expected_answer="The default faithfulness threshold is 0.90.",
        actual_answer="The default faithfulness threshold is 0.90.",
    )

    result = evaluate_semantic_case(
        case,
        thresholds=QualityThresholds(),
        provider=provider,
    )

    assert result.passed is True
    assert result.failure_bucket is None
    assert len(result.metrics) == 4
    assert all(metric.passed for metric in result.metrics)
    assert provider.call_count == 1


@pytest.mark.pr_gate
def test_ungrounded_claim_fails_as_prompt_drift() -> None:
    provider = StubSemanticProvider(
        SemanticScores(
            semantic_similarity=0.91,
            source_faithfulness=0.50,
            answer_relevance=0.92,
            hallucination_count=1,
        )
    )
    case = GoldenCase(
        case_id="rag_halluc_01",
        query="What is the threshold?",
        context_chunks=["Default faithfulness is 0.90."],
        actual_answer="The threshold is 0.50.",
    )

    result = evaluate_semantic_case(
        case,
        thresholds=QualityThresholds(),
        provider=provider,
    )

    assert result.passed is False
    assert result.failure_bucket == "prompt_drift"
    failing_names = {metric.metric_name for metric in result.metrics if not metric.passed}
    assert failing_names == {"source_faithfulness", "hallucination_count"}


def test_invalid_threshold_and_empty_context_fail_before_provider_calls() -> None:
    provider = StubSemanticProvider(
        SemanticScores(
            semantic_similarity=1.0,
            source_faithfulness=1.0,
            answer_relevance=1.0,
            hallucination_count=0,
        )
    )

    with pytest.raises(ValidationError):
        QualityThresholds(source_faithfulness=1.2)

    case = GoldenCase(
        case_id="rag_invalid",
        query="Invalid case",
        context_chunks=[],
        actual_answer="Any answer",
    )

    with pytest.raises(ValidationError):
        evaluate_semantic_case(
            case,
            thresholds=QualityThresholds(),
            provider=provider,
        )
    assert provider.call_count == 0


def test_cosine_similarity_handles_zero_vectors() -> None:
    score = cosine_similarity([0.0, 0.0, 0.0], [0.5, 0.5, 0.707])

    assert score == 0.0
    assert not isnan(score)


def test_provider_timeout_is_classified_as_tool_timeout() -> None:
    case = GoldenCase(
        case_id="rag_timeout",
        query="What is the threshold?",
        context_chunks=["The threshold is 0.90."],
        actual_answer="The threshold is 0.90.",
    )

    result = evaluate_semantic_case(
        case,
        thresholds=QualityThresholds(),
        provider=TimeoutSemanticProvider(),
    )

    assert result.passed is False
    assert result.failure_bucket == "tool_timeout"


def test_loader_validates_json_dataset(tmp_path: Path) -> None:
    dataset_path = tmp_path / "golden.json"
    dataset_path.write_text(
        json.dumps(
            {
                "dataset_id": "golden_rag_v1",
                "version": "1",
                "dataset_type": "regression",
                "cases": [
                    {
                        "case_id": "rag_001",
                        "query": "What is the threshold?",
                        "context_chunks": ["The threshold is 0.90."],
                        "actual_answer": "The threshold is 0.90.",
                    }
                ],
            }
        )
    )

    dataset = load_semantic_dataset(dataset_path)

    assert dataset.dataset_id == "golden_rag_v1"
    assert len(dataset.cases) == 1
