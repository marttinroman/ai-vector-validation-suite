# Instrument LLM, vector, and MCP tool calls with redacted OpenTelemetry spans

**Tracker Key:** AVVS-15 ([GitHub Issue #15](https://github.com/marttinroman/ai-vector-validation-suite/issues/15))
**Epic:** EPIC-AVVS-14-tracing-trajectory-reporting (Tracing, Trajectory Grading & Stakeholder Reporting — [#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
**Related FR:** `FR-008`
**Priority:** High
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** AI / Agent Engineer (Priya Nair)
**I want to** every LLM call, vector query, and MCP tool call instrumented with vendor-agnostic OpenTelemetry (OpenInference) spans with automatic secret redaction
**So that** traces export seamlessly to self-hosted Langfuse or Arize Phoenix without risking credential leaks

---

## Scope

### In Scope

- Context-manager/decorator instrumentation emitting OpenInference-aligned span attributes (operation kind, model, latency_ms, token counts, cost_usd, status).
- Redaction processor scrubbing bearer tokens, API keys (`sk-*`, `ghp_*`), and secret env values from span attributes.
- OTLP / in-memory exporter wiring controlled via `AVVS_OTEL_EXPORTER_ENDPOINT` and `AVVS_LANGFUSE_HOST`.

### Out of Scope

- Proprietary vendor-locked SDK decorators that bypass OpenTelemetry.

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Nested RAG + tool execution emits parent and child OTel spans

- **Given:** an evaluation run executing one vector retrieval, one MCP tool call, and one LLM generation
- **When:** tracing is captured with the in-memory/OTLP exporter
- **Then:** three child spans are linked under the parent run trace with accurate `latency_ms`, token counts, and run ID

### Scenario 2: Bearer tokens and API keys are scrubbed before span export

- **Given:** a tool call whose metadata or arguments accidentally include `Authorization: Bearer sk-secret-12345`
- **When:** the span redaction processor executes prior to export
- **Then:** the exported attribute value replaces the secret with `[REDACTED]` and zero raw secret substrings appear in trace output

### Scenario 3: Unset OTLP endpoint runs silently with local trace IDs

- **Given:** `AVVS_OTEL_EXPORTER_ENDPOINT` is `None` in CI
- **When:** an instrumented evaluation executes
- **Then:** spans record locally without network errors or latency stalls

---

## Business Rules

- Credentials and bearer tokens must never be persisted in span attributes or logs.
- Instrumentation overhead must add `< 5ms` per traced operation.

---

## Workflow

1. Initialize tracer provider with redaction span processor.
2. Wrap retrieval, tool, and LLM calls in semantic spans.
3. Export via OTLP if configured; attach trace/run ID to `EvalRun`.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

Self-hosted Langfuse (`localhost:3000`) & Arize Phoenix (`localhost:6006`).

### Core Harness / Backend

`src/avvs/observability/tracing.py`, `tests/test_otel_tracing.py`.

### Datasets / Vector & Storage

OTLP span payloads + `EvalRun.run_id`.

---

## Dependencies

### Blocked By

- None

### Blocks

- **AVVS-16** ([#16](https://github.com/marttinroman/ai-vector-validation-suite/issues/16) — Grade multi-step agent tool-call trajectories for accuracy, schemas, and loops), **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run)

### Related Stories

- **AVVS-13** ([#13](https://github.com/marttinroman/ai-vector-validation-suite/issues/13) — Export embedding clusters and drift telemetry to Arize Phoenix)

---

## Definition of Done

- [ ] Implementation complete and aligned with Pydantic v2 / TypeScript strict contracts
- [ ] Unit tests passing with `> 80%` coverage on deterministic logic
- [ ] Integration / golden fixture benchmark passing via `pytest` / Promptfoo
- [ ] Zero leaked secrets verified by Gitleaks (`.gitleaks.toml`)
- [ ] Pull Request reviewed and CI `pr-merge-gate` green
- [ ] Documentation and GitHub Project #3 status updated
- [ ] All Gherkin acceptance criteria scenarios verified

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/stories/STORY-AVVS-15-otel-openinference-spans/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-008`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
