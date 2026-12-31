# Implementation Plan: AVVS-21 - Measure NeMo Guardrails Attack Success Rate (ASR) reduction vs. latency delta

## Overview

Implement **measure nemo guardrails attack success rate (asr) reduction vs. latency delta** as a contract-first, testable capability aligned with `FR-013`.

**Acceptance Criteria**
- **Scenario 1:** Given a 20-attack suite where unguarded ASR is `0.40` (p95 `320ms`) and guarded ASR is `0.05` (p95 `410ms`); When the guardrail delta benchmark completes both passes; Then the report outputs `baseline_asr = 0.40`, `guarded_asr = 0.05`, `asr_reduction_pct = 87.5`, and `added_latency_ms = 90.0`
- **Scenario 2:** Given a delta comparison attempt where the guarded run used a different dataset hash or model ID than the unguarded baseline; When paired parity validation runs; Then the comparator raises a parity mismatch error rather than reporting an invalid ASR delta
- **Scenario 3:** Given an unguarded baseline run that already achieves `baseline_asr = 0.0`; When delta metrics are calculated; Then `asr_reduction_pct` is safely reported as `0.0` with zero runtime `ZeroDivisionError`

## Technical Approach

**Chosen approach**
- Implement story behavior in small, independently testable modules.
- Validate inputs with Pydantic v2 before network, provider, or database work.
- Return canonical `CaseResult`, `MetricScore`, `EvalRun`, or reporting structures.
- Preserve timeout, fail-fast, tier, and cost-control settings from `AVVSSettings`.

**Alternatives considered**
- Direct provider calls inside tests: rejected due to nondeterminism and transport coupling.
- Ad hoc JSON dictionaries: rejected because they duplicate canonical schemas.
- Separate models for CLI, HTTP, and reports: rejected because one canonical model should feed all surfaces.

**Why this approach**
- ✅ Deterministic unit and integration coverage.
- ✅ Clear stage ordering and short-circuit behavior.
- ✅ Stable JSON, OpenAPI, pytest, and report integration.
- ❌ Trade-off: Adapter and contract boilerplate is required, but prevents drift.

**Library verification**
- The project pins Pydantic v2, Pydantic Settings, pytest, and PyYAML.
- Context7 verification was unavailable in this environment. Verify chosen external APIs against the exact installed package versions before use.

## Scope & Technical Notes

**In scope**
- Paired benchmark runner executing an identical attack payload set with guardrails off vs. on (pluggable NeMo Guardrails / Guardrails AI / policy filter interface).
- Delta calculator outputting `baseline_asr`, `guarded_asr`, `asr_reduction_pct`, and `added_latency_ms`.
- Integration of `asr_delta` into `Scorecard`.

**Core implementation hint**
`src/avvs/security/guardrail_delta.py`, `tests/test_guardrail_delta.py`.

**Existing foundations**
- `src/avvs/schemas.py`
- `src/avvs/config.py`
- `.context/SRS/api-contracts.yaml`
- `pyproject.toml`
- `requirements.txt`

## UI/UX Design (if applicable)

No graphical UI is required for this story.

For CLI, GitHub Step Summary, Markdown, HTML, or PR output:
- Put status and blocking outcome first.
- Include affected case IDs and exact metric deltas.
- Separate functional, security, and infrastructure outcomes.
- Never print prompts, secrets, credentials, or raw token data.
- Flush artifacts before a non-zero process exit.

## Types & Type Safety
- Reuse existing Pydantic v2 models where applicable.
- Add fields only to canonical contracts that need them.
- Validate enum, range, identifier, and collection constraints at boundaries.
- Use timezone-aware UTC timestamps for run records.
- Serialize only `model_dump(mode="json")` output.

## Implementation Checklist
- [ ] Confirm inputs and acceptance scenarios from `story.md`.
- [ ] Add or update Pydantic settings/contracts and OpenAPI parity if required.
- [ ] Implement the smallest domain module for the behavior.
- [ ] Add adapter seams for external providers/databases/services.
- [ ] Implement deterministic validation and canonical failure classification.
- [ ] Add success, failure, boundary, timeout, and missing-dependency tests.
- [ ] Emit stable JSON/CLI/report artifacts.
- [ ] Verify secret redaction and no network calls in offline unit tests.
- [ ] Run targeted pytest tests, lint, and the smallest relevant CI validation.

## Files to Create or Modify
- `src/avvs/`: domain module and orchestration code for this story.
- `src/avvs/schemas.py`: only if the canonical contract needs fields.
- `src/avvs/config.py`: only if story-specific settings are required.
- `tests/`: unit and integration coverage.
- `datasets/`: only for versioned reproducible fixtures.
- `.context/SRS/api-contracts.yaml`: only for HTTP-facing changes.
- `artifacts/`: generated run/report output, not source implementation.

Story source: `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-21-guardrail-delta-benchmarks/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-21-guardrail-delta-benchmarks/acceptance-test-plan.md`

Mapped test outlines:
- Should calculate exact ASR delta, reduction percentage, and added p95 latency on matched paired runs
- Should reject guardrail comparison when payload hash or target model differs between runs

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
