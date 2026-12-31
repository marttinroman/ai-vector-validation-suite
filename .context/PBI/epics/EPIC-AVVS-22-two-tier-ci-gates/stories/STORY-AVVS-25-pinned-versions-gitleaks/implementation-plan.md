# Implementation Plan: AVVS-25 - Enforce pinned eval versions, Gitleaks secret checks, and finalized AGENTS.md contracts

## Overview

Implement **enforce pinned eval versions, gitleaks secret checks, and finalized agents.md contracts** as a contract-first, testable capability aligned with `FR-016`.

**Acceptance Criteria**
- **Scenario 1:** Given `requirements.txt` where every package uses `==` exact versions and zero secrets exist in tracked files; When the repo hygiene test suite and Gitleaks job run in CI; Then both checks pass with exit code `0`
- **Scenario 2:** Given a modified `requirements.txt` containing `deepeval>=2.0.0` instead of an exact `==` pin; When the version-pinning hygiene test runs; Then the test fails immediately listing the unpinned line to prevent silent upstream score drift
- **Scenario 3:** Given an environment containing `OPENAI_API_KEY` or `AVVS_` secret tokens; When settings or diagnostic logs are serialized for CI output; Then zero raw secret values are printed to stdout, stderr, or artifacts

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
- Deterministic hygiene test verifying every non-comment package in `requirements.txt` uses exact `==` version pinning.
-  Hygiene check verifying `.env` is gitignored, `.gitleaks.toml` is valid, and zero secret env vars are echoed by CLI/config helpers.
- Update project identity placeholders in `AGENTS.md` / `CLAUDE.md` to match `.agents/project.yaml` (`AVVS` stack).

**Core implementation hint**
`tests/test_repo_hygiene.py`, `.gitleaks.toml`, `AGENTS.md`, `CLAUDE.md`, `.agents/project.yaml`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-25-pinned-versions-gitleaks/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-25-pinned-versions-gitleaks/acceptance-test-plan.md`

Mapped test outlines:
- Should pass repository hygiene audit on pinned requirements, gitignore, gitleaks, and project contracts
- Should reject floating, tilde, or bare package specifiers in requirements parser
- Should mask secret API tokens when serializing configuration or diagnostic output

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
