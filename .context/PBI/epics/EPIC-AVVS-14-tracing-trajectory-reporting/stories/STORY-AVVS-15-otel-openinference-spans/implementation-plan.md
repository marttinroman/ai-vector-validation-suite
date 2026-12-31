# Implementation Plan: AVVS-15 - Instrument LLM, vector, and MCP tool calls with redacted OpenTelemetry spans

## Overview

Implement **instrument llm, vector, and mcp tool calls with redacted opentelemetry spans** as a contract-first, testable capability aligned with `FR-008`.

**Acceptance Criteria**
- **Scenario 1:** Given an evaluation run executing one vector retrieval, one MCP tool call, and one LLM generation; When tracing is captured with the in-memory/OTLP exporter; Then three child spans are linked under the parent run trace with accurate `latency_ms`, token counts, and run ID
- **Scenario 2:** Given a tool call whose metadata or arguments accidentally include `Authorization: Bearer sk-secret-12345`; When the span redaction processor executes prior to export; Then the exported attribute value replaces the secret with `[REDACTED]` and zero raw secret substrings appear in trace output
- **Scenario 3:** Given `AVVS_OTEL_EXPORTER_ENDPOINT` is `None` in CI; When an instrumented evaluation executes; Then spans record locally without network errors or latency stalls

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
- Context-manager/decorator instrumentation emitting OpenInference-aligned span attributes (operation kind, model, latency_ms, token counts, cost_usd, status).
- Redaction processor scrubbing bearer tokens, API keys (`sk-*`, `ghp_*`), and secret env values from span attributes.
- OTLP / in-memory exporter wiring controlled via `AVVS_OTEL_EXPORTER_ENDPOINT` and `AVVS_LANGFUSE_HOST`.

**Core implementation hint**
`src/avvs/observability/tracing.py`, `tests/test_otel_tracing.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-15-otel-openinference-spans/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-15-otel-openinference-spans/acceptance-test-plan.md`

Mapped test outlines:
- Should emit linked parent and child OpenInference spans for retrieval, tool, and LLM operations
- Should scrub bearer tokens and API keys from span attributes and exception events prior to export
- Should execute with under 5ms instrumentation overhead when OTLP endpoint is unset

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
