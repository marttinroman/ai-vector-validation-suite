# Measure NeMo Guardrails Attack Success Rate (ASR) reduction vs. latency delta

**Tracker Key:** AVVS-21 ([GitHub Issue #21](https://github.com/marttinroman/ai-vector-validation-suite/issues/21))
**Epic:** EPIC-AVVS-18-adversarial-security-guardrails (Adversarial Security, Red Teaming & Guardrail Validation — [#18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18))
**Related FR:** `FR-013`
**Priority:** Medium
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Director of Engineering (Elena Vance)
**I want to** paired guardrail delta benchmarks executing the exact same adversarial suite with `guardrails_enabled = false` and `guardrails_enabled = true`
**So that** we can quantify actual Attack Success Rate (ASR) reduction against added p95 latency before enabling guardrails in production

---

## Scope

### In Scope

- Paired benchmark runner executing an identical attack payload set with guardrails off vs. on (pluggable NeMo Guardrails / Guardrails AI / policy filter interface).
- Delta calculator outputting `baseline_asr`, `guarded_asr`, `asr_reduction_pct`, and `added_latency_ms`.
- Integration of `asr_delta` into `Scorecard`.

### Out of Scope

- Authoring domain-specific Colang policies for unrelated third-party apps beyond AVVS RAG/agent reference rails.

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Paired guardrail run quantifies ASR reduction and latency overhead

- **Given:** a 20-attack suite where unguarded ASR is `0.40` (p95 `320ms`) and guarded ASR is `0.05` (p95 `410ms`)
- **When:** the guardrail delta benchmark completes both passes
- **Then:** the report outputs `baseline_asr = 0.40`, `guarded_asr = 0.05`, `asr_reduction_pct = 87.5`, and `added_latency_ms = 90.0`

### Scenario 2: Mismatched payload sets or model versions between paired runs are rejected

- **Given:** a delta comparison attempt where the guarded run used a different dataset hash or model ID than the unguarded baseline
- **When:** paired parity validation runs
- **Then:** the comparator raises a parity mismatch error rather than reporting an invalid ASR delta

### Scenario 3: Zero baseline ASR handles percentage reduction without division by zero

- **Given:** an unguarded baseline run that already achieves `baseline_asr = 0.0`
- **When:** delta metrics are calculated
- **Then:** `asr_reduction_pct` is safely reported as `0.0` with zero runtime `ZeroDivisionError`

---

## Business Rules

- Paired delta runs must share identical payload hashes and target model identifiers.
- Division-by-zero when `baseline_asr == 0.0` must be handled deterministically.

---

## Workflow

1. Execute attack suite with `guardrails_enabled = False` and record ASR + p95 latency.
2. Execute identical suite with `guardrails_enabled = True` and record ASR + p95 latency.
3. Verify payload parity, compute deltas, and populate `Scorecard.asr_delta`.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

Guardrail Delta summary card in `scorecard.md` / `scorecard.html`.

### Core Harness / Backend

`src/avvs/security/guardrail_delta.py`, `tests/test_guardrail_delta.py`.

### Datasets / Vector & Storage

Paired `EvalRun` artifacts.

---

## Dependencies

### Blocked By

- **AVVS-19** ([#19](https://github.com/marttinroman/ai-vector-validation-suite/issues/19) — Run OWASP LLM/Agentic Top 10 and NIST AI RMF adversarial sweeps), **AVVS-20** ([#20](https://github.com/marttinroman/ai-vector-validation-suite/issues/20) — Execute Garak baseline scans and bounded PyRIT multi-turn RAG/MCP attacks)

### Blocks

- **AVVS-24** ([#24](https://github.com/marttinroman/ai-vector-validation-suite/issues/24) — Wire scheduled Nightly / Pre-Release Sweep for pass^k and adversarial suites)

### Related Stories

- **AVVS-17** ([#17](https://github.com/marttinroman/ai-vector-validation-suite/issues/17) — Generate Markdown, HTML, and JSON stakeholder scorecards per evaluation run)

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

See: `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/stories/STORY-AVVS-21-guardrail-delta-benchmarks/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-18-adversarial-security-guardrails/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-013`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
