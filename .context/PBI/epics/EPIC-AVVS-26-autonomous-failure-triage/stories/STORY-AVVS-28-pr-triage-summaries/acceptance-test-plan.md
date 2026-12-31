# Acceptance Test Plan: STORY-AVVS-28-pr-triage-summaries — Emit structured root-cause triage Markdown summaries for PR comments and Step Summaries

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-28 ([GitHub Issue #28](https://github.com/marttinroman/ai-vector-validation-suite/issues/28))
**Parent Epic:** EPIC-AVVS-26-autonomous-failure-triage (Autonomous Failure Triage & MCP Integration — [#26](https://github.com/marttinroman/ai-vector-validation-suite/issues/26))
**Related SRS Requirement:** `FR-018`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** Risk Score = 7 (MEDIUM: New feature +3, User-visible PR/Step Summary +2, Explicit ACs +2) — Reviewer-facing triage output & `gh` fallback
- **Triage Decision:** **Full Testing**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Actionable Summary) | Clusters for `retrieval_miss` (3) + `tool_timeout` (1) | Yes | Generate (Cluster Fixtures) | Verifies separated sections & playbooks |
| AC2 (Missing Token Fallback) | Mock `gh pr comment` returning exit code `1` (HTTP 403) | Yes | Modify (Subprocess Mock) | Preserves local `triage-summary.md` |
| AC3 (Zero Regressions & 64KB Cap) | `clusters=[]` and 500-case failure fixture | Yes | Generate (Boundary Fixtures) | Banner check + `< 64 KB` assertion |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Mateo Silva (Senior Agentic SDET) — reads actionable root-cause summaries directly on failed PRs
- **Secondary Persona:** Elena Vance (Director of Engineering) — distinguishes infra timeouts from real security/quality blockers
- **Value Proposition & KPI Impact:** Formats `TriageCluster` data into concise, `< 64 KB` GitHub Flavored Markdown with remediation playbooks and non-fatal PR comment fallback.
- **Related User Journey:** Journey 3 (Step 3 & Alternative Path 1) — Triage Summary emission with graceful credential fallback

### Technical Context
- **Core Modules / Files:** `src/avvs/reporting/triage.py`, `tests/test_triage_summary.py`
- **Runner API / CLI Surface:** `POST /api/evaluations/{runId}/triage` (`markdownSummary`)
- **Overall Complexity:** **Low** — GFM formatting, `< 64 KB` truncation cap on large failure lists, and graceful HTTP 403 / missing-token fallback.

### Inherited Epic Context (From `EPIC-AVVS-26-autonomous-failure-triage/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - 500-case failure list exceeding GitHub Step Summary `64 KB` budget (`EPIC-AVVS-26` Tech Risk 2).
  - Read-only fork PR token returning HTTP 403 on `gh pr comment` (`EPIC-AVVS-26` Integration Risk 1).
- **Epic Refinement Guidance Applied:** Truncate inline `case_ids` per cluster at 15 items (`"... and N more in triage.json"`) and treat PR comment failures as non-fatal warnings.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Visual distinction between functional/security regressions and `tool_timeout` infrastructure failures.
- **Recommended Resolution (Pre-Implementation):** Render two distinct top-level sections: `### Functional & Security Regressions` vs `### Infrastructure & Transport Timeouts (Non-Model)`.

### Missing Information / Gap Identified
- **Gap:** Idempotency / safety if `post_pr_comment=False` (default) during local `pytest` runs.
- **Recommended Addition:** Default `post_pr_comment: bool = False`; never invoke `gh pr comment` unless explicitly requested via CLI flag.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** 500 failing cases with verbose IDs generate an `85 KB` Markdown string that GitHub Step Summary silently truncates mid-table, breaking Markdown rendering.
- **Expected Deterministic Behavior:** Cluster formatter caps inline case IDs to top 15 per bucket and guarantees `len(markdown.encode("utf-8")) < 65536`.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** 500 failing cases with verbose IDs generate an `85 KB` Markdown string that GitHub Step Summary silently truncates mid-table, breaking Markdown rendering. -> **Then:** Cluster formatter caps inline case IDs to top 15 per bucket and guarantees `len(markdown.encode("utf-8")) < 65536`.

---

## Step 4: Test Design

### Parametrization Matrix: Triage Summary Rendering & Fallback Matrix

| cluster_scenario | gh_comment_status | expected_exit_ok | max_bytes |
| --- | --- | --- | --- |
| `mixed_functional_and_timeout` | `not_requested` | `True` | `65536` |
| `mixed_functional_and_timeout` | `http_403_forbidden` | `True (graceful warning)` | `65536` |
| `500_failures_stress` | `not_requested` | `True (truncated list)` | `65536` |
| `zero_clusters_clean` | `not_requested` | `True (clean banner)` | `65536` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should separate functional regressions from tool_timeout failures with per-bucket remediation guidance**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Row 1)

**Preconditions:**
- 2 `TriageCluster` items: `retrieval_miss` (3 cases) and `tool_timeout` (1 case).

**Test Steps:**
1. Call `render_triage_markdown(clusters)` and write `triage-summary.md`.

**Expected Result:**
- Markdown contains separate headings for Functional/Security Regressions and Infrastructure Timeouts, lists case IDs, and prints concrete remediation hints.

**Test Data:**
```json
{"clusters": [{"bucket": "retrieval_miss", "case_count": 3}, {"bucket": "tool_timeout", "case_count": 1}]}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should preserve local triage-summary.md and exit cleanly when optional PR comment posting fails with 403**

- **Related Scenario:** Scenario 2 (Graceful Fallback NFR)
- **Type:** Negative / Resilience | **Priority:** High | **Test Level:** Integration | **Parametrized:** Yes (Row 2)

**Preconditions:**
- Mock `gh pr comment` subprocess raising permission error (`HTTP 403`).

**Test Steps:**
1. Call `publish_triage_summary(clusters, output_dir=tmp_path, post_pr_comment=True, pr_number=99)`.

**Expected Result:**
- Does NOT raise unhandled exception; `tmp_path / "triage-summary.md"` exists and is complete; logs non-fatal warning.

**Test Data:**
```json
{"post_pr_comment": true, "simulated_gh_error": "HTTP 403: Resource not accessible by integration"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should keep Markdown summary under 64 KB on 500-case failure bursts and render clean banner on zero failures**

- **Related Scenario:** Scenario 3 & 4 (Zero-Failure Banner + 64 KB Size Cap Edge Case)
- **Type:** Boundary | **Priority:** Medium | **Test Level:** Unit | **Parametrized:** Yes (Rows 3–4)

**Preconditions:**
- Empty `[]` cluster list and synthetic 500-case `TriageCluster`.

**Test Steps:**
1. Render Markdown for both fixtures and measure UTF-8 byte length.

**Expected Result:**
- Zero-cluster run renders `No regressions detected against baseline`; 500-case run truncates inline IDs with `... and 485 more` and stays `< 65536` bytes.

**Test Data:**
```json
{"stress_case_count": 500, "max_utf8_bytes": 65536}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Render two distinct top-level sections: `### Functional & Security Regressions` vs `### Infrastructure & Transport Timeouts (Non-Model)`.
2. **Close Specification Gap:** Default `post_pr_comment: bool = False`; never invoke `gh pr comment` unless explicitly requested via CLI flag.
3. **Guard Shift-Left Edge Case in Implementation:** Cluster formatter caps inline case IDs to top 15 per bucket and guarantees `len(markdown.encode("utf-8")) < 65536`.
