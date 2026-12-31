# Acceptance Test Plan: STORY-AVVS-15-otel-openinference-spans — Instrument LLM, vector, and MCP tool calls with redacted OpenTelemetry spans

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-15 ([GitHub Issue #15](https://github.com/marttinroman/ai-vector-validation-suite/issues/15))
**Parent Epic:** EPIC-AVVS-14-tracing-trajectory-reporting (Tracing, Trajectory Grading & Stakeholder Reporting — [#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14))
**Related SRS Requirement:** `FR-008`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Security credential/token redaction inside exported telemetry + External OTLP integration
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Nested Spans) | Simulated RAG run (1 retriever + 1 tool + 1 LLM) | Yes | Generate (InMemorySpanExporter) | Verifies parent-child hierarchy offline |
| AC2 (Secret Redaction) | Fake `sk-test-*`, `ghp_*`, `Bearer *` tokens in args & errors | Yes | Generate (Synthetic Fake Tokens) | Safe fake prefixes avoiding Gitleaks hits |
| AC3 (Unset OTLP Endpoint) | `AVVS_OTEL_EXPORTER_ENDPOINT=None` | Yes | Modify (Env Config) | Zero network calls, `< 5ms` overhead |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Priya Nair (AI / Agent Engineer) — inspects vendor-agnostic nested spans in Langfuse / Phoenix
- **Secondary Persona:** Elena Vance (Director of Engineering) — requires zero secret leakage into observability backends
- **Value Proposition & KPI Impact:** Captures OpenInference GenAI spans across LLM, retriever, and MCP tool calls while guaranteeing secret scrubbing.
- **Related User Journey:** Journey 1 (Step 3) & Journey 2 (Step 3) — OTel trace emission and inspection

### Technical Context
- **Core Modules / Files:** `src/avvs/observability/tracing.py`, `tests/test_otel_tracing.py`
- **Runner API / CLI Surface:** Cross-cutting instrumentation across `/api/evaluations` & CLI runners
- **Overall Complexity:** **Medium** — Parent-child span context propagation, recursive secret redaction, and `< 5ms` overhead budget.

### Inherited Epic Context (From `EPIC-AVVS-14-tracing-trajectory-reporting/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Nested or pattern-embedded bearer tokens bypassing key-only redaction (`EPIC-AVVS-14` Tech Risk 1).
  - Blocking OTLP exporter retries stalling CI when Docker is stopped (`EPIC-AVVS-14` Integration Risk 1).
- **Epic Refinement Guidance Applied:** Scrub both sensitive key names AND token value regexes (`Bearer ...`, `sk-*`, `ghp_*`) recursively.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** How token cost (`cost_usd`) is attached when using offline/local models with `$0.00` API billing.
- **Recommended Resolution (Pre-Implementation):** Default `llm.cost_usd = 0.0` explicitly on spans rather than `None` so downstream aggregators sum cleanly.

### Missing Information / Gap Identified
- **Gap:** Behavior when a traced tool call raises an unhandled exception.
- **Recommended Addition:** Record span status `ERROR` with scrubbed exception message (redacting any secret in the exception text!) before re-raising.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Exception message itself echoes a failed auth header (e.g., `RuntimeError("401 Unauthorized for Bearer sk-live-998877")`).
- **Expected Deterministic Behavior:** Redaction processor scrubs exception event attributes on the span so `sk-live-998877` is replaced with `[REDACTED]`.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Exception message itself echoes a failed auth header (e.g., `RuntimeError("401 Unauthorized for Bearer sk-live-998877")`). -> **Then:** Redaction processor scrubs exception event attributes on the span so `sk-live-998877` is replaced with `[REDACTED]`.

---

## Step 4: Test Design

### Parametrization Matrix: Recursive Secret Redaction Pattern Matrix

| attribute_key | raw_value_pattern | expected_scrubbed |
| --- | --- | --- |
| `http.authorization` | `Bearer tok_example_12345` | `[REDACTED]` |
| `tool.args` | `{"api_key": "secret_val", "q": "hello"}` | `{"api_key": "[REDACTED]", "q": "hello"}` |
| `error.message` | `Auth failed for sk-proj-fake000000` | `Auth failed for [REDACTED]` |
| `retriever.top_k` | `5` | `5` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should emit linked parent and child OpenInference spans for retrieval, tool, and LLM operations**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** High | **Test Level:** Integration | **Parametrized:** No

**Preconditions:**
- Tracer initialized with in-memory span exporter.

**Test Steps:**
1. Execute parent `trace_eval_run("run_1")` wrapping `trace_retriever`, `trace_tool`, and `trace_llm`.
2. Inspect captured spans.

**Expected Result:**
- 4 spans recorded sharing identical `trace_id`; 3 child spans reference parent `span_id` with `openinference.span.kind` in `{"RETRIEVER", "TOOL", "LLM"}`.

**Test Data:**
```json
{"run_id": "run_1", "operations": ["RETRIEVER", "TOOL", "LLM"]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should scrub bearer tokens and API keys from span attributes and exception events prior to export**

- **Related Scenario:** Scenario 2 & 4 (Security Redaction + Exception Event Scrubbing)
- **Type:** Negative | **Priority:** Critical | **Test Level:** Unit / Security | **Parametrized:** Yes (Rows 1–4)

**Preconditions:**
- Redacting span processor active.

**Test Steps:**
1. Record span attributes and a raised exception containing synthetic credential strings.
2. Serialize exported span dictionary to JSON and search for raw secret substrings.

**Expected Result:**
- Zero occurrences of raw secret substrings; non-sensitive `q` and `top_k` values remain intact.

**Test Data:**
```json
{"query": "hello", "top_k": 5}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should execute with under 5ms instrumentation overhead when OTLP endpoint is unset**

- **Related Scenario:** Scenario 3 (Offline Performance Boundary)
- **Type:** Boundary | **Priority:** Medium | **Test Level:** Unit / Performance | **Parametrized:** No

**Preconditions:**
- `AVVS_OTEL_EXPORTER_ENDPOINT = None`.

**Test Steps:**
1. Time 100 no-op traced calls and compute mean per-span overhead.

**Expected Result:**
- Zero network sockets opened; mean overhead `< 5.0` ms per span.

**Test Data:**
```json
{"iterations": 100, "max_mean_overhead_ms": 5.0}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Default `llm.cost_usd = 0.0` explicitly on spans rather than `None` so downstream aggregators sum cleanly.
2. **Close Specification Gap:** Record span status `ERROR` with scrubbed exception message (redacting any secret in the exception text!) before re-raising.
3. **Guard Shift-Left Edge Case in Implementation:** Redaction processor scrubs exception event attributes on the span so `sk-live-998877` is replaced with `[REDACTED]`.
