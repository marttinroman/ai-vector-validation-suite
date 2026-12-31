# Enforce deterministic pre-judge schema, citation, and budget gates

**Tracker Key:** AVVS-8 ([GitHub Issue #8](https://github.com/marttinroman/ai-vector-validation-suite/issues/8))
**Epic:** EPIC-AVVS-5-core-eval-harness (Core Offline LLM & RAG Evaluation Harness — [#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Related FR:** `FR-003`
**Priority:** High
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** AI / Agent Engineer (Priya Nair)
**I want to** deterministic assertions (Pydantic v2 / Zod schemas, exact citation ID/URL verification, policy regexes, and token/latency budgets) to execute strictly before LLM-as-a-Judge calls
**So that** obvious structural or grounding failures are caught in milliseconds without wasting paid judge tokens

---

## Scope

### In Scope

- Stage-1 deterministic validator checking output JSON/object schemas (Pydantic v2), allowed retrieved chunk IDs/URLs, forbidden policy regex patterns, `max_tokens`, and `max_latency_ms`.
- Short-circuit flag (`judge_skipped = True`, `failure_bucket = "schema_violation"`) when `fail_fast_on_deterministic` is enabled.
- Unit tests achieving `> 80%` coverage on all deterministic validators.

### Out of Scope

- Embedding cosine distance or LLM-as-a-Judge rubric scoring (covered in US 1.1).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Valid payload passes Stage 1 and proceeds to semantic stage

- **Given:** an LLM output conforming to the Pydantic schema, citing only retrieved `chunk_id`s, matching zero forbidden regexes, and within token/latency budgets
- **When:** the Stage-1 deterministic gate executes
- **Then:** Stage 1 passes in `< 2s` for a 50-case batch with `judge_skipped = False`

### Scenario 2: Fabricated citation ID short-circuits paid judge invocation

- **Given:** an LLM response citing `chunk_999` which is absent from the retrieved `context_chunks` and `fail_fast_on_deterministic = True`
- **When:** the Stage-1 deterministic gate evaluates citation integrity
- **Then:** the case fails immediately with `judge_skipped = True`, `failure_bucket = "schema_violation"`, and zero LLM-as-a-Judge calls are made for that case

### Scenario 3: Latency budget boundary breach is flagged accurately

- **Given:** a case configured with `max_latency_ms = 2000` whose recorded response latency is `2001` ms
- **When:** budget assertions execute
- **Then:** the budget metric records `passed = False` with exact actual (`2001`) vs threshold (`2000`) values

---

## Business Rules

- Stage-1 deterministic assertions must always execute at `stage_order = 1` before any judge model call.
- Batch of 50 deterministic evaluations must complete in `< 2 seconds`.

---

## Workflow

1. Receive candidate output payload + retrieved chunk metadata + runtime telemetry.
2. Run schema -> citation -> regex -> token/latency assertions.
3. If failed and `fail_fast_on_deterministic` is enabled, emit failed `CaseResult` with `judge_skipped = True`.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

N/A

### Core Harness / Backend

Python 3.11+, `src/avvs/evaluators/deterministic.py`, Pydantic v2 validators, `tests/test_deterministic_gates.py`.

### Datasets / Vector & Storage

In-memory evaluation against `GoldenCase` and `CaseResult` contracts.

---

## Dependencies

### Blocked By

- None

### Blocks

- **AVVS-6** ([#6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6) — Run pytest-native semantic and RAG faithfulness evaluations), **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard)

### Related Stories

- **AVVS-11** ([#11](https://github.com/marttinroman/ai-vector-validation-suite/issues/11) — Compute deterministic offline IR metrics (Recall@K, Precision@K, MRR, NDCG@K))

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

See: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-8-deterministic-prejudge-gates/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-003`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
