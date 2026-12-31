# Implementation Plan: AVVS-28 - Emit structured root-cause triage Markdown summaries for PR comments and Step Summaries

## Overview

Implement **emit structured root-cause triage markdown summaries for pr comments and step summaries** as a contract-first, testable capability aligned with `FR-018`.

**Acceptance Criteria**
- **Scenario 1:** Given two `TriageCluster` records (`retrieval_miss` on 3 cases and `tool_timeout` on 1 case); When the triage Markdown formatter executes; Then `triage-summary.md` separates functional regressions from infrastructure timeouts, lists affected `case_ids`, and includes remediation guidance per bucket
- **Scenario 2:** Given a CI or local run where PR write permissions are unavailable; When triage summary emission runs; Then `triage-summary.md` is written to disk (and `$GITHUB_STEP_SUMMARY` if set) with exit code `0` and a gentle info notice
- **Scenario 3:** Given an `EvalRun` with zero `TriageCluster` items; When the triage summary formatter runs; Then `triage-summary.md` outputs a single-line `No regressions detected against baseline` confirmation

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
- Markdown renderer (`triage-summary.md`) presenting each `TriageCluster` with bucket badge, regressed case IDs, metric delta vs. baseline, and concrete remediation playbook hint.
- Explicit visual separation between infrastructure timeouts (`tool_timeout`) and functional/security regressions.
- Optional CLI flag to append to `$GITHUB_STEP_SUMMARY` or post/update a PR comment via `gh pr comment` when authorized.

**Core implementation hint**
`src/avvs/reporting/triage.py`, `tests/test_triage_summary.py`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/stories/STORY-AVVS-28-pr-triage-summaries/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/stories/STORY-AVVS-28-pr-triage-summaries/acceptance-test-plan.md`

Mapped test outlines:
- Should separate functional regressions from tool_timeout failures with per-bucket remediation guidance
- Should preserve local triage-summary.md and exit cleanly when optional PR comment posting fails with 403
- Should keep Markdown summary under 64 KB on 500-case failure bursts and render clean banner on zero failures

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
