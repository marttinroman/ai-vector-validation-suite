# Enforce pinned eval versions, Gitleaks secret checks, and finalized AGENTS.md contracts

**Tracker Key:** AVVS-25 ([GitHub Issue #25](https://github.com/marttinroman/ai-vector-validation-suite/issues/25))
**Epic:** EPIC-AVVS-22-two-tier-ci-gates (Two-Tier CI/CD Quality Gates & Repo Hygiene — [#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
**Related FR:** `FR-016`
**Priority:** High
**Story Points:** 2
**Status:** To Do
**Assignee:** null

---

## User Story

**As a** Director of Engineering (Elena Vance)
**I want to** automated CI verification of exact `==` pinned evaluation dependencies, Gitleaks secret scanning tests, and synchronized `AGENTS.md` / `CLAUDE.md` project contracts
**So that** silent metric score drift and accidental API key or MCP credential leaks are structurally prevented

---

## Scope

### In Scope

- Deterministic hygiene test verifying every non-comment package in `requirements.txt` uses exact `==` version pinning.
-  Hygiene check verifying `.env` is gitignored, `.gitleaks.toml` is valid, and zero secret env vars are echoed by CLI/config helpers.
- Update project identity placeholders in `AGENTS.md` / `CLAUDE.md` to match `.agents/project.yaml` (`AVVS` stack).

### Out of Scope

- External enterprise Vault / AWS KMS provisioning.

---

## Acceptance Criteria (Gherkin format)

### Scenario 1: Exact pinned requirements.txt and clean repo pass hygiene check

- **Given:** `requirements.txt` where every package uses `==` exact versions and zero secrets exist in tracked files
- **When:** the repo hygiene test suite and Gitleaks job run in CI
- **Then:** both checks pass with exit code `0`

### Scenario 2: Floating dependency specifier in requirements.txt fails CI hygiene gate

- **Given:** a modified `requirements.txt` containing `deepeval>=2.0.0` instead of an exact `==` pin
- **When:** the version-pinning hygiene test runs
- **Then:** the test fails immediately listing the unpinned line to prevent silent upstream score drift

### Scenario 3: Config string representation masks sensitive API keys

- **Given:** an environment containing `OPENAI_API_KEY` or `AVVS_` secret tokens
- **When:** settings or diagnostic logs are serialized for CI output
- **Then:** zero raw secret values are printed to stdout, stderr, or artifacts

---

## Business Rules

- All dependencies in `requirements.txt` must use exact `==` version pins.
- Zero secrets may ever be printed in logs, trace spans, or scorecards.

---

## Workflow

1. Run Gitleaks job in CI on full commit diff.
2. Run `tests/test_repo_hygiene.py` validating `requirements.txt` pins, `.gitignore` rules, and `AGENTS.md` / `.agents/project.yaml` consistency.

---

## Mockups / Artifacts

- CLI terminal output + structured JSON/Markdown/HTML artifacts (`scorecard.md`, `scorecard.html`, `scorecard.json`, `triage-summary.md`) aligned with `.context/SRS/api-contracts.yaml`.

---

## Technical Notes

### Reporting / CLI Surface

N/A

### Core Harness / Backend

`tests/test_repo_hygiene.py`, `.gitleaks.toml`, `AGENTS.md`, `CLAUDE.md`, `.agents/project.yaml`.

### Datasets / Vector & Storage

N/A

---

## Dependencies

### Blocked By

- None

### Blocks

- **AVVS-23** ([#23](https://github.com/marttinroman/ai-vector-validation-suite/issues/23) — Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard)

### Related Stories

- **AVVS-15** ([#15](https://github.com/marttinroman/ai-vector-validation-suite/issues/15) — Instrument LLM, vector, and MCP tool calls with redacted OpenTelemetry spans)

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

See: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-25-pinned-versions-gitleaks/acceptance-test-plan.md` (created in Fase 5)

**Test Cases Expected:** Detailed test cases covering happy path, validation/error handling, boundary/edge cases, and secret/security hygiene.

---

## Related Documentation

- **Epic:** `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/epic.md`
- **PRD:** `.context/PRD/user-journeys.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md` (`FR-016`)
- **API Contracts:** `.context/SRS/api-contracts.yaml`
