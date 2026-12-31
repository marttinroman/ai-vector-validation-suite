# Implementation Plan: AVVS-23 - Wire fast PR Merge Gate (< 5 min) with 30-50 golden cases and Step Summary scorecard

## Overview

Implement **wire fast pr merge gate (< 5 min) with 30-50 golden cases and step summary scorecard** as a contract-first, testable capability aligned with `FR-014`.

**Acceptance Criteria**
- **Scenario 1:** Given a Pull Request targeting `main` with passing deterministic, IR, and 30–50 golden cases; When the `pr-merge-gate` GitHub Actions job executes; Then the job succeeds in `< 5 minutes`, uploads `scorecard.{json,md,html}` artifacts, and renders the Markdown scorecard in `$GITHUB_STEP_SUMMARY`
- **Scenario 2:** Given a Pull Request that breaks chunk retrieval below `Recall@5` threshold with `AVVS_FAIL_FAST_ON_DETERMINISTIC=true`; When `pr-merge-gate` runs Stage 1; Then the job exits `1` in `< 1 minute`, skips Stage-2 judge invocations, and publishes the failing retrieval scorecard
- **Scenario 3:** Given `AVVS_PR_GOLDEN_MAX_CASES=50` and a PR dataset accidentally containing 250 cases; When the PR gate loader validates dataset size; Then it enforces or warns on the `pr_golden_max_cases` budget so PR runtime and cost cannot silently explode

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
- Curated 30–50 case golden PR dataset (`datasets/golden_pr_gate_v1.json`).
- Update `pr-merge-gate` job in `.github/workflows/eval.yml` to run Stage-1 deterministic + IR + golden semantic suite, upload `artifacts/scorecard.*`, and publish `scorecard.md` to `$GITHUB_STEP_SUMMARY`.
- Fail-fast short-circuit mode skipping judge calls on deterministic gate failure.

**Core implementation hint**
`.github/workflows/eval.yml`, `datasets/golden_pr_gate_v1.json`, CLI entrypoint `python -m avvs.cli run --tier pr_gate`.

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

Story source: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-23-fast-pr-gate/story.md`

## Test Case Traceability

Acceptance test plan: `.context/PBI/epics/EPIC-AVVS-22-two-tier-ci-gates/stories/STORY-AVVS-23-fast-pr-gate/acceptance-test-plan.md`

Mapped test outlines:
- Should pass 35-case PR gate with zero external API keys and append scorecard to GITHUB_STEP_SUMMARY
- Should flush failing scorecard to disk and Step Summary before exiting non-zero on Stage-1 regression
- Should reject PR golden dataset exceeding AVVS_PR_GOLDEN_MAX_CASES cap

## Implementation Verification
- Targeted pytest suite passes.
- Negative and boundary fixtures produce exact errors/buckets.
- External provider calls are mocked or skipped in PR/unit execution.
- JSON artifacts validate against Pydantic/OpenAPI contracts.
- CLI/GitHub output is written before a non-zero exit.
- Gitleaks reports no credential or secret exposure.
