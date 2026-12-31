# Tracing, Trajectory Grading & Stakeholder Reporting

**Tracker Key:** AVVS-14 ([GitHub Issue #14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
**Status:** To Do
**Priority:** HIGH
**Phase:** Phase 2: Core Observability & Reporting (Sprint 2-3)
**Total Story Points:** 11 SP

---

## Epic Description

Provides full-stack vendor-agnostic observability, multi-step agent action grading, and executive-ready CI reporting.

Instruments LLM calls, vector queries, and MCP tool executions with OpenTelemetry (OpenInference) semantic spans (exportable to self-hosted Langfuse and Arize Phoenix), grades multi-step tool-call trajectories (tool selection, argument schemas, infinite-loop detection, step budgets), and compiles unified Markdown/HTML/JSON stakeholder scorecards on every CI run.

**Business Value:**
Cuts agent root-cause debugging time from hours to minutes and translates raw evaluation metrics into a single executive release-readiness scorecard (grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per task, ASR delta).

---

## User Stories

1. **AVVS-15** ([#15](https://github.com/marttinroman/ai-vector-validation-suite/issues/15)) — `FR-008` (3 SP) — As a AI / Agent Engineer (Priya Nair), I want to every LLM call, vector query, and MCP tool call instrumented with vendor-agnostic OpenTelemetry (OpenInference) spans with automatic secret redaction, so that traces export seamlessly to self-hosted Langfuse or Arize Phoenix without risking credential leaks.
2. **AVVS-16** ([#16](https://github.com/marttinroman/ai-vector-validation-suite/issues/16)) — `FR-009` (5 SP) — As a AI / Agent Engineer (Priya Nair), I want to automated trajectory evaluation grading tool selection, argument schemas, consecutive loop detection, and step-count budgets, so that broken or looping multi-step agent behaviors are caught even when the final text answer sounds plausible.
3. **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17)) — `FR-010` (3 SP) — As a Director of Engineering (Elena Vance), I want to every evaluation run to generate structured Markdown, HTML, and JSON stakeholder scorecards reporting grounded pass rate, hallucination rate, trajectory accuracy, p95 latency, cost per task, and guardrail ASR delta, so that release readiness is auditable on one page without reading raw CI logs.

---

## Scope

### In Scope

- OpenTelemetry (OpenInference) span wrapper with automatic secret/token redaction targeting Langfuse and Arize Phoenix.
- Trajectory grader checking allowed tool names, Pydantic/Zod tool argument schemas, consecutive loop detection, and step-count efficiency.
- Unified scorecard generator producing `scorecard.json`, `scorecard.md` (GitHub Step Summary ready), and accessible `scorecard.html` (WCAG AA contrast >= 4.5:1).

### Out of Scope (Future)

- Hosted commercial observability SaaS subscriptions.
- Real-time streaming Grafana dashboards (artifacts are JSON/MD/HTML ready for downstream ingestion).

---

## Acceptance Criteria (Epic Level)

1. Instrumented runs emit nested OTel spans with zero API keys or `Authorization` headers in span attributes.
2. Trajectory grader catches wrong tool selection, invalid tool JSON arguments, and repeated-call loops deterministically.
3. Every evaluation run outputs `scorecard.json`, `scorecard.md`, and semantic keyboard-accessible `scorecard.html` containing all required KPI fields.

---

## Related Functional Requirements

- **FR-008:** Emit vendor-agnostic OpenTelemetry (OpenInference) spans
- **FR-009:** Grade multi-step agent tool-call trajectories
- **FR-010:** Generate automated Markdown/HTML/JSON stakeholder scorecards

See: `.context/SRS/functional-specs.md`

---

## Technical Considerations

- **OTel Spans:** Uses `openinference-semantic-conventions` naming (`llm`, `retriever`, `tool`) with an in-memory exporter fallback for unit testing and offline CI.
- **Redaction:** Mandatory attribute scrubber stripping `api_key`, `token`, `secret`, `password`, and `Authorization` patterns.
- **Accessibility:** `scorecard.html` uses semantic `<table>`, `<th scope="col">`, text badges (`PASS`/`FAIL`, not color-only), and `>= 4.5:1` contrast.

---

## Dependencies

### External Dependencies

- Optional self-hosted Langfuse (`profile: langfuse`) and Arize Phoenix (`profile: phoenix`)

### Internal Dependencies

- Epic 1 (`CaseResult`, `MetricScore`) and Epic 2 (`IR` metrics)

### Blocks

- **AVVS-22** ([#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22) — Two-Tier CI/CD Quality Gates & Repo Hygiene), **AVVS-26** ([#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26) — Autonomous Failure Triage & MCP Integration)

---

## Success Metrics

### Functional Metrics

- `0` sensitive credential substrings present across exported OTel span attributes.
- `100%` of required KPI fields populated (`N/A` when tier skipped, never missing).

### Business Metrics

- Single-page release readiness visibility for engineering leadership on every PR and nightly run.

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
| --- | --- | --- | --- |
| Sensitive prompts or bearer tokens accidentally exported in trace attributes | High | Low | Enforce mandatory span attribute redaction processor tested with seeded bearer tokens and API keys. |

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/feature-test-plan.md` (created in Fase 5)

### Test Coverage Requirements

- **Unit Tests:** `> 80%` coverage on deterministic evaluators, calculators, schemas, and formatters.
- **Integration Tests:** Adapter contracts, golden dataset loaders, CLI & scorecard pipelines.
- **CI Quality Gate Validation:** End-to-end execution inside GitHub Actions (`pr-merge-gate` / `nightly-sweep`).

---

## Implementation Plan

See: `.context/PBI/epics/EPIC-AVVS-14-tracing-trajectory-reporting/feature-implementation-plan.md` (created in Fase 6)

### Recommended Story Order

1. **AVVS-15** — Instrument LLM, vector, and MCP tool calls with redacted OpenTelemetry spans (3 SP)
2. **AVVS-16** — Grade multi-step agent tool-call trajectories for accuracy, schemas, and loops (5 SP)
3. **AVVS-17** — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run (3 SP)

### Estimated Effort

- **Development:** 1 sprint
- **Testing & Calibration:** 0.5 sprint
- **Total:** 1.5 sprints (11 SP)

---

## Related Documentation

- **PRD:** `.context/PRD/executive-summary.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md`
- **Architecture:** `.context/SRS/architecture-specs.md`
- **API Contracts:** `.context/SRS/api-contracts.yaml`
