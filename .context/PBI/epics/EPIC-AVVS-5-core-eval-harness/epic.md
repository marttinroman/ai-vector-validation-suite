# Core Offline LLM & RAG Evaluation Harness

**Tracker Key:** AVVS-5 ([GitHub Issue #5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Status:** To Do
**Priority:** CRITICAL
**Phase:** Phase 1: Foundation (Sprint 1-2)
**Total Story Points:** 16 SP

---

## Epic Description

Establishes the code-first, offline semantic and RAG evaluation engine across both Python (`pytest` + DeepEval + RAGAS) and declarative TypeScript/YAML (`Promptfoo`).

This epic implements a deterministic-first execution pipeline so zero-cost schema, citation, regex, and budget assertions short-circuit bad outputs before invoking paid LLM-as-a-Judge models, while calibrating judge trust against a human-labeled golden dataset (`>= 85%` agreement) and measuring `pass@k` / `pass^k` stability.

**Business Value:**
Eliminates manual spot-checking on Pull Requests, blocks silent prompt drift and ungrounded hallucinations automatically in CI, and reduces paid LLM-as-a-Judge token spend by >= 40% via deterministic pre-judge gating.

---

## User Stories

1. **AVVS-6** ([#6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6)) — `FR-001` (5 SP) — As a Senior Agentic SDET (Mateo Silva), I want to run `pytest`-native semantic evaluations (DeepEval + RAGAS) enforcing configurable default thresholds (`similarity >= 0.85`, `faithfulness >= 0.90`, `relevance >= 0.88`, `0 hallucinations`), so that regressed LLM/RAG outputs fail CI automatically with exact claim and chunk diagnostics.
2. **AVVS-7** ([#7](https://github.com/marttinroman/ai-vector-validation-suite/issues/7)) — `FR-002` (3 SP) — As a Senior Agentic SDET (Mateo Silva), I want to a declarative TypeScript/YAML matrix runner (Promptfoo) comparing prompt variants and model providers against a baseline, so that before-and-after evaluation diffs can be reviewed directly on Pull Requests.
3. **AVVS-8** ([#8](https://github.com/marttinroman/ai-vector-validation-suite/issues/8)) — `FR-003` (3 SP) — As a AI / Agent Engineer (Priya Nair), I want to deterministic assertions (Pydantic v2 / Zod schemas, exact citation ID/URL verification, policy regexes, and token/latency budgets) to execute strictly before LLM-as-a-Judge calls, so that obvious structural or grounding failures are caught in milliseconds without wasting paid judge tokens.
4. **AVVS-9** ([#9](https://github.com/marttinroman/ai-vector-validation-suite/issues/9)) — `FR-004` (5 SP) — As a Senior Agentic SDET (Mateo Silva), I want to a human-labeled golden calibration runner reporting judge agreement (`>= 85%`) alongside `pass@k` and `pass^k` multi-run consistency metrics, so that automated judge scores remain trustworthy and flaky non-deterministic regressions are exposed.

---

## Scope

### In Scope

- `pytest`-native semantic and RAG grounding assertions via DeepEval + RAGAS enforcing default thresholds (`similarity >= 0.85`, `faithfulness >= 0.90`, `relevance >= 0.88`, `0 hallucinations`).
- Declarative Promptfoo TS/YAML matrix comparisons generating PR-ready evaluation diffs.
- Stage-1 deterministic pre-judge gates (Pydantic v2 / Zod schemas, exact chunk/URL citation verification, regex policy checks, token/latency budgets) with `judge_skipped` short-circuiting.
- Human-labeled golden calibration runner (`>= 85%` agreement floor) and `pass@k` / `pass^k` multi-run consistency calculator.

### Out of Scope (Future)

- Custom fine-tuning or training of bespoke judge LLMs.
- Full sandboxed OS/browser action solvers via UK AISI Inspect AI (deferred post-MVP optional module).

---

## Acceptance Criteria (Epic Level)

1. `pytest tests/ -v` executes semantic similarity, faithfulness, answer relevance, and hallucination checks with exit code `1` on any threshold breach.
2. Promptfoo matrix config validates cleanly and outputs structured JSON + Markdown diff tables against a baseline run.
3. Seeded schema and citation violations fail in `< 2 seconds` per 50 cases with `judge_skipped = true` and zero LLM judge API calls.
4. Calibration report computes human-vs-judge agreement and emits a blocking/warning flag whenever agreement drops below `0.85`.

---

## Related Functional Requirements

- **FR-001:** Execute `pytest`-native semantic evaluations (DeepEval + RAGAS)
- **FR-002:** Execute declarative TypeScript/YAML prompt & model matrix evaluations (Promptfoo)
- **FR-003:** Execute deterministic pre-judge assertions before LLM-as-a-Judge calls
- **FR-004:** Run judge calibration and `pass@k` / `pass^k` consistency checks

See: `.context/SRS/functional-specs.md`

---

## Technical Considerations

- **Python Modules:** `src/avvs/config.py` (`QualityThresholds`), `src/avvs/schemas.py` (`GoldenDataset`, `CaseResult`, `MetricScore`), plus new `src/avvs/evaluators/` modules.
- **TS/YAML Runner:** `promptfooconfig.yaml` invoked via CLI without coupling to proprietary hosted dashboards.
- **Data Storage:** Versioned JSON/YAML golden and calibration datasets committed under `datasets/` (no hardcoded SQL schemas).
- **Security:** Provider API keys read strictly from environment variables (`OPENAI_API_KEY`, etc.), never serialized into `CaseResult` artifacts.

---

## Dependencies

### External Dependencies

- LLM/embedding provider APIs (or local mock/deterministic test doubles for CI baseline)

### Internal Dependencies

- Fase 3 foundation (`src/avvs/config.py`, `src/avvs/schemas.py`, `pyproject.toml`)

### Blocks

- **AVVS-14** ([#14](https://github.com/marttinroman/ai-vector-validation-suite/issues/14) — Tracing, Trajectory Grading & Stakeholder Reporting), **AVVS-22** ([#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22) — Two-Tier CI/CD Quality Gates & Repo Hygiene), **AVVS-26** ([#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26) — Autonomous Failure Triage & MCP Integration)

---

## Success Metrics

### Functional Metrics

- Deterministic gate latency `< 2s` per 50 cases.
- `100%` reproducible pass/fail exit codes on seeded golden fixtures.

### Business Metrics

- Judge agreement `>= 85%` vs. human-labeled calibration set.
- `>= 40%` reduction in PR judge token spend via pre-judge short-circuiting.

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
| --- | --- | --- | --- |
| Upstream DeepEval/RAGAS updates alter default metric scoring formulas silently | High | Medium | Pin exact framework versions in `requirements.txt` and validate against the golden calibration fixture on upgrade PRs. |
| Transient HTTP 429/5xx judge API errors cause flaky PR failures | Medium | Medium | Implement bounded exponential backoff (max 3 retries) and classify transport errors separately from `prompt_drift`. |

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/feature-test-plan.md` (created in Fase 5)

### Test Coverage Requirements

- **Unit Tests:** `> 80%` coverage on deterministic evaluators, calculators, schemas, and formatters.
- **Integration Tests:** Adapter contracts, golden dataset loaders, CLI & scorecard pipelines.
- **CI Quality Gate Validation:** End-to-end execution inside GitHub Actions (`pr-merge-gate` / `nightly-sweep`).

---

## Implementation Plan

See: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/feature-implementation-plan.md` (created in Fase 6)

### Recommended Story Order

1. **AVVS-6** — Run pytest-native semantic and RAG faithfulness evaluations (5 SP)
2. **AVVS-7** — Execute declarative Promptfoo YAML prompt and model matrices (3 SP)
3. **AVVS-8** — Enforce deterministic pre-judge schema, citation, and budget gates (3 SP)
4. **AVVS-9** — Validate LLM judge calibration agreement and pass@k / pass^k stability (5 SP)

### Estimated Effort

- **Development:** 1.5 sprints
- **Testing & Calibration:** 0.5 sprint
- **Total:** 2 sprints (16 SP)

---

## Related Documentation

- **PRD:** `.context/PRD/executive-summary.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md`
- **Architecture:** `.context/SRS/architecture-specs.md`
- **API Contracts:** `.context/SRS/api-contracts.yaml`
