# Feature Test Plan: EPIC-AVVS-14-tracing-trajectory-reporting — Tracing, Trajectory Grading & Stakeholder Reporting

**Date:** 2026-12-30
**QA Lead:** AI-TestOps Shift-Left QA
**Epic Tracker Key:** AVVS-14 ([GitHub Issue #14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
**Status:** Approved (Shift-Left Baseline)

---

## 1. Business Context Analysis

### Business Value & Key Value Propositions
- Guarantees vendor-agnostic GenAI observability via OpenTelemetry (OpenInference) spans with zero leaked credentials.
- Grades multi-step agent trajectories (tool choice, Pydantic/Zod arg schemas, loop detection, step efficiency) rather than only final text.
- Translates technical runs into accessible, single-page executive scorecards (`scorecard.json`, `scorecard.md`, `scorecard.html`).

### Success Metrics (KPIs Impacted)
- `0` leaked secrets or bearer tokens in OTel span attributes or reports (SRS NFR Section 2).
- Stakeholder scorecard emitted on `100%` of CI runs with WCAG AA (`>= 4.5:1` contrast) HTML compliance.

### User Impact (PRD Personas)
- **Priya Nair (AI / Agent Engineer — Primary):** Debugs multi-step MCP tool loops and nested OTel spans in Langfuse/Phoenix.
- **Elena Vance (Director of Engineering — Primary):** Reviews executive release scorecards (`grounded_pass_rate`, `hallucination_rate`, `p95_latency_ms`, `cost_per_task_usd`, `asr_delta`).

### Critical User Journeys Enabled
- **Journey 1 (Step 4):** Publishing PR Step Summary & HTML/JSON stakeholder scorecards.
- **Journey 3 (Steps 2–3):** Separating agent tool loops/timeouts and surfacing executive release posture.

---

## 2. Technical Architecture Analysis

### Architecture Components Involved
- **CLI / Reporting Surface:** `scorecard.md` (GitHub Step Summary), standalone accessible `scorecard.html`, and `scorecard.json`.
- **Core Harness / Backend:** `src/avvs/observability/tracing.py`, `src/avvs/evaluators/trajectory.py`, `src/avvs/reporting/scorecard.py`.
- **Runner OpenAPI Contracts:** `GET /api/evaluations/{runId}/scorecard` (per `.context/SRS/api-contracts.yaml`).
- **Datasets & Storage:** `TrajectoryStep`, `Scorecard`, and `EvalRun` models in `src/avvs/schemas.py`.
- **External / Optional Docker Services:** Optional self-hosted Langfuse (`localhost:3000`, `profile: langfuse`) and Arize Phoenix (`localhost:6006`, `profile: phoenix`).

### Critical Integration Points
**Internal Integration Points:**
- Redaction SpanProcessor -> OTLP / InMemory SpanExporter (`FR-008`).
- Trajectory Grader (`TrajectoryStep[]`) -> `CaseResult` -> Scorecard Aggregator (`FR-009` -> `FR-010`).

**External Integration Points:**
- OTel TracerProvider <-> OTLP Collector / Langfuse / Arize Phoenix endpoints.

**Critical Data Flow:**
```text
Instrumented EvalRun (Spans + CaseResults + TrajectorySteps) -> Secret Redactor -> OTLP Export + Scorecard Aggregator -> scorecard.{json,md,html}
```

---

## 3. Risk Analysis

### Technical Risks
#### Technical Risk 1: Nested or URL-encoded secrets bypass naive key-name span redaction
- **Impact:** High | **Likelihood:** Medium | **Area Affected:** OTel Redaction Processor (`FR-008`)
- **Mitigation Strategy:** Scrub both sensitive attribute keys (`authorization`, `api_key`, `token`, `secret`, `password`) AND regex value patterns (`Bearer\s+\S+`, `sk-[A-Za-z0-9_-]+`, `gh[pousr]_[A-Za-z0-9_]+`) recursively across strings, dicts, and lists.
- **Test Coverage Required:** Adversarial redaction unit tests with nested JSON tool args, Bearer headers, and GitHub/OpenAI token prefixes.

#### Technical Risk 2: Small-sample p95 latency calculation or zero-case vacuous truth (`0/0 -> 100% PASS`)
- **Impact:** High | **Likelihood:** Medium | **Area Affected:** Scorecard Aggregator (`FR-010`)
- **Mitigation Strategy:** Reject empty `EvalRun.results` with `ValueError` (never report passing scorecard on 0 cases) and use deterministic nearest-rank/linear interpolation for `p95_latency_ms` even when `N=1`.
- **Test Coverage Required:** Unit tests for `N=0` (error), `N=1`, `N=20`, and `N=100` latency distributions.

### Business Risks
#### Business Risk 1: Color-only red/green HTML indicators fail accessibility & executive readability
- **Impact on Business:** Violates SRS NFR Section 5 (WCAG 2.1 AA) and creates ambiguity in printed/monochrome audit exports.
- **Impact on Users:** Elena Vance & accessibility-reliant reviewers.
- **Likelihood:** Low
- **Mitigation Strategy:** Enforce explicit text labels (`PASS`, `FAIL`, `N/A`), `<th scope="col">`, and high-contrast CSS tokens (`>= 4.5:1`).

### Integration Risks
#### Integration Risk 1: OTLP Span Exporter <-> Unreachable Langfuse/Phoenix endpoint
- **What Could Go Wrong:** Blocking OTLP retry timeouts add 30+ seconds to CI runs when Docker is stopped.
- **Impact:** Medium
- **Mitigation:** Only attach network OTLP exporter when `AVVS_OTEL_EXPORTER_ENDPOINT` is explicitly set; default to fast non-blocking in-memory/noop span collection.

---

## 4. Critical Analysis & Questions for PO / Dev

### Ambiguities Identified
**Ambiguity 1** (*Found in STORY-AVVS-16 (#16)*):
- **Question:** ForDev: When grading trajectory `loop_detected`, are tool arguments compared after canonical JSON key-sorting (`{"a":1,"b":2}` == `{"b":2,"a":1}`) or raw string equality?
- **Impact if Unclarified:** Dict key order differences could hide real infinite tool loops.

**Ambiguity 2** (*Found in STORY-AVVS-17 (#17)*):
- **Question:** ForPO: Should `cost_per_task_usd` divide `total_cost_usd` by *all* cases in `EvalRun` or only cases that actually invoked an LLM (`not judge_skipped`)?
- **Impact if Unclarified:** Changes reported unit economics when Stage-1 short-circuits 50% of cases.

### Missing Information
**Missing 1:** Exact consecutive-repeat threshold default for `loop_detected` in `FR-009`.
- **Needed For:** Deterministic boundary tests (2 identical calls = retry vs. 3 identical calls = loop).
- **Recommended Default / Suggestion:** Default `max_consecutive_repeats = 2` (so the 3rd identical consecutive `(tool_name, canonical_args)` call flags `loop_detected = True`).

### Suggested Improvements (Before Implementation)
**Improvement 1** (*Affects STORY-AVVS-16 (#16)*):
- **Current State:** Loop detection mentions identical `(tool_name, args)` without specifying canonical serialization.
- **Suggested Change:** Canonicalize `args` with `json.dumps(args, sort_keys=True)` before comparing consecutive steps.
- **Quality Benefit:** Eliminates false negatives from dictionary key ordering.

---

## 5. Test Strategy & NFR Validation

### Test Scope
- **In Scope:** Deterministic unit tests (`> 80%` coverage), Pydantic v2 / OpenAPI 3.0.3 schema parity, offline fixture integration tests, CLI exit-code verification, and NFR latency/hygiene assertions.
- **Out of Scope (This Epic):**
  - Langfuse or Arize Phoenix internal UI browser E2E testing (third-party OSS containers).

### Test Levels & Tooling
- **Unit Testing (`pytest`):** `> 80%` coverage on calculators, validators, redactors, and formatters using zero-network deterministic fixtures.
- **Integration Testing (`pytest` + CLI / Docker profiles):** Adapter contracts, multi-stage pipeline handoffs, and graceful offline degradation when optional Docker services (`pgvector`, `Phoenix`, `Langfuse`) are stopped.
- **Contract Testing (Pydantic v2 + OpenAPI 3.0.3):** Verify generated payloads conform to `src/avvs/schemas.py` and `.context/SRS/api-contracts.yaml`.
- **End-to-End CI Pipeline Testing (GitHub Actions):** Validate `pr-merge-gate` (`< 5 min`) and `nightly-sweep` behavior, exit codes, Gitleaks secret hygiene, and `$GITHUB_STEP_SUMMARY` artifact publishing.

### Entry & Exit Criteria
- **Entry Criteria:** Epic & child stories synced in GitHub Issues + `.context/PBI/`; Fase 3 `src/avvs/` contracts compiled; shift-left ambiguities reviewed.
- **Exit Criteria:** All child Story `acceptance-test-plan.md` suites passing; `> 80%` deterministic unit coverage; `0` Gitleaks findings; CI green on PR.

### Story-Level Test Estimates
- `AVVS-15` (#15 — OTel OpenInference spans & redaction): 6 test outlines + secret-pattern parametrization.
- `AVVS-16` (#16 — Agent trajectory grading): 7 test outlines + tool-sequence/loop matrix.
- `AVVS-17` (#17 — Stakeholder scorecards): 6 test outlines + HTML accessibility & KPI boundary checks.
