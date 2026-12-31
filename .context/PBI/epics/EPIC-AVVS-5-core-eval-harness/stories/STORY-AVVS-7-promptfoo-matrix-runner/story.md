# Execute declarative Promptfoo YAML prompt and model matrices

**Tracker Key:** AVVS-7 ([GitHub Issue #7](https://github.com/marttinroman/ai-vector-validation-suite/issues/7))
**Epic:** EPIC-AVVS-5-core-eval-harness (Core Offline LLM & RAG Evaluation Harness — [#5](https://github.com/marttinroman/ai-vector-validation-suite/issues/5))
**Related FR:** `FR-002`
**Priority:** High
**Story Points:** 3
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Senior Agentic SDET (Mateo Silva)
**I want to** a declarative TypeScript/YAML matrix runner (Promptfoo) comparing prompt variants and model providers against a baseline
**So that** before-and-after evaluation diffs can be reviewed directly on Pull Requests

---

## Scope

### In Scope

- Production-ready `promptfooconfig.yaml` matrix layout covering prompt templates, model providers, and deterministic/rubric assertions.
- CLI wrapper script validating YAML config and generating JSON + PR-ready Markdown diff summaries.
- Baseline diff comparison (`current` vs `baseline` evaluation artifact).

### Out of Scope

- Promptfoo Red Team OWASP adversarial probes (covered in US 4.1).
- Hosted SaaS Promptfoo cloud accounts (100% local/CI CLI execution).

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Prompt matrix comparison produces structured PR diff table

- **Given:** a valid `promptfooconfig.yaml` with two prompt variants and a saved baseline JSON result
- **When:** the matrix runner executes across the golden test vars
- **Then:** it outputs a JSON evaluation artifact and a Markdown diff table highlighting pass-rate and latency deltas per prompt variant

### Scenario 2: Malformed YAML configuration fails pre-flight validation

- **Given:** a `promptfooconfig.yaml` missing required `prompts` or `tests` keys
- **When:** the runner performs pre-flight schema validation
- **Then:** execution aborts with exit code `1` and a clear field-level validation message without invoking external model providers

### Scenario 3: Provider timeout is isolated in diff output

- **Given:** one model provider in a 2-provider matrix times out on a single test case
- **When:** the matrix run completes
- **Then:** the timed-out cell is flagged explicitly as a transport timeout rather than silently corrupting the entire diff artifact

---

## Business Rules

- YAML configuration must be validated prior to making paid LLM provider requests.
- Diff summaries must remain self-contained Markdown suitable for GitHub Step Summaries.

---

## Workflow

1. Engineer updates `promptfooconfig.yaml` or prompt template files.
2. Runner validates YAML schema and executes Promptfoo CLI.
3. Diff comparator computes metric deltas against baseline JSON and writes Markdown summary.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

Markdown diff table formatted for GitHub PR comments / Step Summaries.

### Core Harness / Backend

`promptfooconfig.yaml`, `cli/` or `scripts/` matrix helper using Zod/YAML validation.

### Datasets / Vector & Storage

Shared test cases sourced from `datasets/` fixtures.

---

## Dependencies

### Blocked By

- None

### Blocks

- **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard)

### Related Stories

- **AVVS-6** ([#6](https://github.com/marttinroman/ai-vector-validation-suite/issues/6) — Run pytest-native semantic and RAG faithfulness evaluations), **AVVS-19** ([#19](https://github.com/marttinroman/ai-vector-validation-suite/issues/19) — Run OWASP LLM/Agentic Top 10 and NIST AI RMF adversarial sweeps)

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

See: `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/stories/STORY-AVVS-7-promptfoo-matrix-runner/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-5-core-eval-harness/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-002`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
