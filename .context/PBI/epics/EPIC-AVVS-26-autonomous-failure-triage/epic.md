# Autonomous Failure Triage & MCP Integration

**Tracker Key:** AVVS-26 ([GitHub Issue #26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26))
**Status:** To Do
**Priority:** MEDIUM
**Phase:** Phase 3: Security, Guardrails & Triage (Sprint 3-4)
**Total Story Points:** 8 SP

---

## Epic Description

Automates failure correlation and root-cause reporting when CI evaluation runs regress.

Compares failing `EvalRun` artifacts against the Last Known Good Build baseline (integrating optional CI / Playwright MCP context with graceful offline fallback), clusters regressions into canonical root-cause buckets (`retrieval_miss`, `prompt_drift`, `schema_violation`, `security_bypass`, `tool_timeout`), and generates concise Markdown triage summaries ready for Pull Request comments and GitHub Step Summaries.

**Business Value:**
Eliminates manual log-archaeology on failed PRs and prevents infrastructure/API timeouts from being misdiagnosed as model hallucinations or security regressions.

---

## User Stories

1. **AVVS-27** ([#27](https://github.com/marttinroman/ai-vector-validation-suite/issues/27)) — `FR-017` (5 SP) — As a Senior Agentic SDET (Mateo Silva), I want to an automated triage engine correlating failing `EvalRun` results against the Last Known Good Build baseline and grouping regressions into canonical `FailureBucket` clusters, so that engineers immediately see whether a broken build came from a retrieval miss, prompt drift, schema error, security bypass, or tool timeout.
2. **AVVS-28** ([#28](https://github.com/marttinroman/ai-vector-validation-suite/issues/28)) — `FR-018` (3 SP) — As a Senior Agentic SDET (Mateo Silva), I want to structured root-cause Markdown summaries generated from `TriageCluster` results for GitHub Step Summaries and optional PR comments, so that reviewers can remediate regressions directly from the PR page without digging through raw pytest logs.

---

## Scope

### In Scope

- Baseline diff & failure clustering engine comparing a failing `EvalRun` JSON against a Last Known Good Build `EvalRun` JSON.
- Canonical classification into `retrieval_miss`, `prompt_drift`, `schema_violation`, `security_bypass`, and `tool_timeout` (`TriageCluster`).
- PR-ready `triage-summary.md` formatter with graceful fallback when optional external MCP/GitHub comment credentials are absent.

### Out of Scope (Future)

- Autonomous self-merging code fixes without human PR review.
- Mandatory paid Jira/Atlassian webhooks.

---

## Acceptance Criteria (Epic Level)

1. Mixed failure runs are deterministically partitioned into the 5 canonical `FailureBucket` clusters with exact newly-regressed case deltas vs. baseline.
2. `tool_timeout` transport failures are strictly separated from functional (`retrieval_miss`, `prompt_drift`) and security (`security_bypass`) regressions.
3. Triage runs succeed 100% offline producing `triage-summary.md` and `triage.json` even when optional MCP/PR tokens are unset.

---

## Related Functional Requirements

- **FR-017:** Cluster failing evals against the Last Known Good Build
- **FR-018:** Emit structured root-cause triage summaries for PR review

See: `.context/SRS/functional-specs.md`

---

## Technical Considerations

- **Data Contracts:** Uses `TriageCluster`, `FailureBucket`, and `EvalRun` already defined in `src/avvs/schemas.py`.
- **Graceful Fallback:** Writing `triage-summary.md` + `$GITHUB_STEP_SUMMARY` requires zero external credentials; optional PR comment posting via `gh` / MCP activates only when explicitly enabled.

---

## Dependencies

### External Dependencies

- Optional GitHub token / Playwright MCP context for enriched artifact inspection

### Internal Dependencies

- Epic 1 (`CaseResult`), Epic 2 (`retrieval_miss`), Epic 3 (`Scorecard`), Epic 5 (CI artifacts)

### Blocks

- None

---

## Success Metrics

### Functional Metrics

- `100%` deterministic bucket classification across all 5 `FailureBucket` types.
- `< 1s` triage execution time on a 500-case `EvalRun` diff.

### Business Metrics

- Actionable root-cause summary attached directly to every failing CI run.

---

## Risks & Mitigations

| Risk | Impact | Probability | Mitigation |
| --- | --- | --- | --- |
| Missing Last Known Good Build artifact on the very first repository run | Low | High | Handle missing baseline gracefully by clustering current failures standalone and noting `baseline: none (initial run)`. |

---

## Testing Strategy

See: `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/feature-test-plan.md` (created in Fase 5)

### Test Coverage Requirements

- **Unit Tests:** `> 80%` coverage on deterministic evaluators, calculators, schemas, and formatters.
- **Integration Tests:** Adapter contracts, golden dataset loaders, CLI & scorecard pipelines.
- **CI Quality Gate Validation:** End-to-end execution inside GitHub Actions (`pr-merge-gate` / `nightly-sweep`).

---

## Implementation Plan

See: `.context/PBI/epics/EPIC-AVVS-26-autonomous-failure-triage/feature-implementation-plan.md` (created in Fase 6)

### Recommended Story Order

1. **AVVS-27** — Cluster failing evaluation cases against Last Known Good Build into root-cause buckets (5 SP)
2. **AVVS-28** — Emit structured root-cause triage Markdown summaries for PR comments and Step Summaries (3 SP)

### Estimated Effort

- **Development:** 0.75 sprint
- **Testing & Calibration:** 0.25 sprint
- **Total:** 1 sprint (8 SP)

---

## Related Documentation

- **PRD:** `.context/PRD/executive-summary.md`, `.context/PRD/mvp-scope.md`
- **SRS:** `.context/SRS/functional-specs.md`
- **Architecture:** `.context/SRS/architecture-specs.md`
- **API Contracts:** `.context/SRS/api-contracts.yaml`
