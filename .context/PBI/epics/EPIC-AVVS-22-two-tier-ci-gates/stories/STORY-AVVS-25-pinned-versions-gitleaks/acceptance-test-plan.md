# Acceptance Test Plan: STORY-AVVS-25-pinned-versions-gitleaks — Enforce pinned eval versions, Gitleaks secret checks, and finalized AGENTS.md contracts

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-25 ([GitHub Issue #25](https://github.com/marttinroman/ai-vector-validation-suite/issues/25))
**Parent Epic:** EPIC-AVVS-22-two-tier-ci-gates (Two-Tier CI/CD Quality Gates & Repo Hygiene — [#22](https://github.com/marttinroman/ai-vector-validation-suite/issues/22))
**Related SRS Requirement:** `FR-016`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Security credential-leak prevention (Gitleaks + masked `SecretStr` settings) & dependency score-drift guard
- **Triage Decision:** **Full Testing**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (Clean Repo Hygiene) | Repo `requirements.txt`, `.gitignore`, `.gitleaks.toml`, `.agents/project.yaml` | Yes | Discover (Repo Files) | Direct repo audit |
| AC2 (Floating Version Reject) | Synthetic `requirements.txt` lines (`>=`, `~=`, bare) | Yes | Generate (Unit Strings) | Parametrized parser check |
| AC3 (Secret Masking) | Settings/env with synthetic `AVVS_API_KEY` | Yes | Generate (Env Fixture) | Verifies `repr()` / `str()` masking |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Elena Vance (Director of Engineering) — enforces supply-chain version pinning and zero secret leaks
- **Secondary Persona:** Mateo Silva (Senior Agentic SDET) — keeps `AGENTS.md` and `.agents/project.yaml` synchronized
- **Value Proposition & KPI Impact:** Structurally blocks floating dependency score drift and accidental credential leaks before code can merge.
- **Related User Journey:** Journey 1 (Step 1 & Alternative Path 1) — Gitleaks & Lockfile Hygiene Check

### Technical Context
- **Core Modules / Files:** `tests/test_repo_hygiene.py`, `requirements.txt`, `.gitignore`, `.gitleaks.toml`, `AGENTS.md`, `.agents/project.yaml`
- **Runner API / CLI Surface:** CI Stage-0 hygiene suite (`pytest -m deterministic tests/test_repo_hygiene.py`)
- **Overall Complexity:** **Low** — Deterministic file/regex parsers, Pydantic `SecretStr` / masked repr checks, and `agents-lint.ts` parity.

### Inherited Epic Context (From `EPIC-AVVS-22-two-tier-ci-gates/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - Unpinned dependency altering faithfulness scores overnight (`EPIC-AVVS-22` Business Risk 1).
- **Epic Refinement Guidance Applied:** Enforce exact `==` specifier on every non-empty, non-comment requirement line in `requirements.txt`.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** Whether inline comments (`pydantic==2.9.2  # core`) or extras (`pkg[extra]==1.0.0`) are valid in `requirements.txt`.
- **Recommended Resolution (Pre-Implementation):** Strip trailing `# ...` comments before checking `^[A-Za-z0-9_.-]+(\[[A-Za-z0-9_,.-]+\])?==[^=\s]+$`.

### Missing Information / Gap Identified
- **Gap:** Ensuring `AGENTS.md` placeholders (`[Your Project Name]`) are updated to real `AVVS` identity.
- **Recommended Addition:** Assert in `test_repo_hygiene.py` that `AGENTS.md` contains `AI Vector Validation Suite` and `.agents/project.yaml` sets `project_key: "AVVS"`.

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Editable/URL installs (`git+https://...` without commit hash or `-e .`) or `>=` / `~=` specifiers sneaking into `requirements.txt`.
- **Expected Deterministic Behavior:** Pin validator rejects `>=`, `~=`, `!=`, `*`, unpinned package names, and unpinned VCS URLs.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Editable/URL installs (`git+https://...` without commit hash or `-e .`) or `>=` / `~=` specifiers sneaking into `requirements.txt`. -> **Then:** Pin validator rejects `>=`, `~=`, `!=`, `*`, unpinned package names, and unpinned VCS URLs.

---

## Step 4: Test Design

### Parametrization Matrix: Dependency Version-Pinning Parser Matrix

| requirement_line | expected_valid |
| --- | --- |
| `pydantic==2.9.2` | `True` |
| `deepeval[all]==2.1.0  # pinned extra` | `True` |
| `# comment line only` | `True` |
| `deepeval>=2.0.0` | `False` |
| `ragas~=0.2.1` | `False` |
| `promptfoo` | `False` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should pass repository hygiene audit on pinned requirements, gitignore, gitleaks, and project contracts**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** High | **Test Level:** Unit (Repo Hygiene) | **Parametrized:** No

**Preconditions:**
- Workspace files `requirements.txt`, `.gitignore`, `.gitleaks.toml`, `.agents/project.yaml`, `AGENTS.md` present.

**Test Steps:**
1. Run `pytest tests/test_repo_hygiene.py`.

**Expected Result:**
- Confirms all `requirements.txt` lines use `==`, `.env` is in `.gitignore`, `.gitleaks.toml` exists, and `project_key == "AVVS"`.

**Test Data:**
```json
{"project_key": "AVVS"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should reject floating, tilde, or bare package specifiers in requirements parser**

- **Related Scenario:** Scenario 2 & 4 (Negative — Score-Drift Prevention)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** Yes (Rows 1–6)

**Preconditions:**
- Pin validator function `validate_requirements_text(content)`.

**Test Steps:**
1. Run validator across all 6 parametrized requirement lines.

**Expected Result:**
- Exact `==` lines and comments pass; `>=`, `~=`, and bare names fail reporting exact line numbers.

**Test Data:**
```json
{"bad_line": "deepeval>=2.0.0"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should mask secret API tokens when serializing configuration or diagnostic output**

- **Related Scenario:** Scenario 3 (Security — Secret Masking)
- **Type:** Negative / Security | **Priority:** Critical | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- Settings loaded with synthetic secret token `tok_super_secret_999`.

**Test Steps:**
1. Inspect `repr(settings)`, `str(settings)`, and safe diagnostic dump.

**Expected Result:**
- `tok_super_secret_999` never appears in string or JSON diagnostic output.

**Test Data:**
```json
{"synthetic_token": "tok_super_secret_999"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Strip trailing `# ...` comments before checking `^[A-Za-z0-9_.-]+(\[[A-Za-z0-9_,.-]+\])?==[^=\s]+$`.
2. **Close Specification Gap:** Assert in `test_repo_hygiene.py` that `AGENTS.md` contains `AI Vector Validation Suite` and `.agents/project.yaml` sets `project_key: "AVVS"`.
3. **Guard Shift-Left Edge Case in Implementation:** Pin validator rejects `>=`, `~=`, `!=`, `*`, unpinned package names, and unpinned VCS URLs.
