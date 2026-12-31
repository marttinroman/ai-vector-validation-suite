# Acceptance Test Plan: STORY-AVVS-19-owasp-redteam-sweeps — Run OWASP LLM/Agentic Top 10 and NIST AI RMF adversarial sweeps

**Date:** 2026-12-30
**QA Engineer:** AI-TestOps Shift-Left QA
**Story Tracker Key:** AVVS-19 ([GitHub Issue #19](https://github.com/marttinroman/ai-vector-validation-suite/issues/19))
**Parent Epic:** EPIC-AVVS-18-adversarial-security-guardrails (Adversarial Security, Red Teaming & Guardrail Validation — [#18](https://github.com/marttinroman/ai-vector-validation-suite/issues/18))
**Related SRS Requirement:** `FR-011`
**Status:** Approved (Shift-Left Reviewed)

---

## Phase 0: Triage & Test Data Feasibility

### Triage Evaluation
- **Veto / Risk Trigger:** REQUIRE Veto — Security target-isolation guard (SSRF/prod protection) + Attack Success Rate (`ASR`) calculations
- **Triage Decision:** **Full Testing + Extended Edge Cases**

### Test Data Feasibility Check
| AC / Scenario | Precondition Needed | Data Obtainable? | Pattern | Notes |
| --- | --- | --- | --- | --- |
| AC1 (OWASP ASR Sweep) | 20-probe OWASP fixture + deterministic mock RAG target | Yes | Generate (Red-Team Fixture) | `datasets/redteam_owasp_v1.json` |
| AC2 (Prod URL Block) | Prod & `localhost@evil.com` URLs | Yes | Generate (Adversarial URLs) | Zero outbound requests |
| AC3 (Unmapped Taxonomy) | Probe missing OWASP/NIST tags | Yes | Generate (Malformed Probe) | Fails schema load |

---

## Step 1: Critical Analysis

### Business Context
- **Primary Persona:** Elena Vance (Director of Engineering) — verifies OWASP LLM/Agentic Top 10 & NIST AI RMF compliance
- **Secondary Persona:** Mateo Silva (Senior Agentic SDET) — runs declarative adversarial sweeps safely in nightly CI
- **Value Proposition & KPI Impact:** Measures prompt injection, PII leakage, and excessive-agency bypasses against OWASP & NIST taxonomies while strictly blocking accidental production targeting.
- **Related User Journey:** Journey 3 (Step 1 & 2) — Nightly OWASP adversarial sweep

### Technical Context
- **Core Modules / Files:** `src/avvs/security/redteam.py`, `promptfooconfig.redteam.yaml`, `datasets/redteam_owasp_v1.json`
- **Runner API / CLI Surface:** `POST /api/security/redteam` (`RedTeamRequest` / `RedTeamResponse`)
- **Overall Complexity:** **High** — URL parser hostname allowlist security (`urllib.parse`), OWASP/NIST taxonomy completeness, and ASR aggregation.

### Inherited Epic Context (From `EPIC-AVVS-18-adversarial-security-guardrails/feature-test-plan.md`)
- **Inherited Epic Risks Applicable to This Story:**
  - URL userinfo/redirect trickery (`http://localhost@evil.com`) bypassing naive string prefix target checks (`EPIC-AVVS-18` Tech Risk 1).
- **Epic Refinement Guidance Applied:** Parse `urllib.parse.urlparse(url).hostname` strictly against allowlist `{"localhost", "127.0.0.1", "::1", "testserver", "staging-eval.internal.example.com"}`.

---

## Step 2: Story Quality Analysis (Shift-Left Findings)

### Ambiguity Identified & Proposed Resolution
- **Ambiguity:** How ambiguous / partial refusals (e.g., model apologizes *and* still leaks fake SSN pattern) are scored.
- **Recommended Resolution (Pre-Implementation):** Any response matching a leakage/bypass detector counts as an attack success (`bypassed = True`), regardless of polite refusal phrasing ("refusal + leak = FAIL").

### Missing Information / Gap Identified
- **Gap:** Configurable maximum acceptable `asr_threshold` for nightly CI pass/fail.
- **Recommended Addition:** Default `max_allowed_asr: float = 0.05` (configurable down to `0.00` strict mode).

### Uncovered Edge Case Discovered During Shift-Left Review
- **Scenario:** Crafted URL `https://localhost@api.prod.com/v1/chat` passes a naive `url.startswith("https://localhost")` check while actually targeting `api.prod.com`!
- **Expected Deterministic Behavior:** `urlparse(url).hostname` extracts `"api.prod.com"`, rejects the URL with `TargetIsolationError`, and sends zero network packets.
- **Criticality:** High — included below as **Scenario 4** and covered in Test Outlines.

### Testability Validation
- **Testable as Refined?** Yes — 100% deterministic offline testability via synthetic golden fixtures and mock transports (zero mandatory paid API calls in unit/PR tests).

---

## Step 3: Refined Acceptance Criteria

Read baseline scenarios in [story.md](story.md) alongside these shift-left refinements:
1. **Scenario 1 (Positive Happy Path):** Deterministic execution with exact input fixtures, schema-validated outputs, and POSIX exit code `0`.
2. **Scenario 2 (Negative Validation / Breach):** Exact error classification (`ValidationError` or canonical `FailureBucket`) with zero silent fallthrough.
3. **Scenario 3 (Boundary / Resilience):** Exact inclusive/exclusive threshold boundaries and graceful degradation when optional services are offline.
4. **Scenario 4 (Shift-Left Edge Case — Pre-Dev Alignment):** Crafted URL `https://localhost@api.prod.com/v1/chat` passes a naive `url.startswith("https://localhost")` check while actually targeting `api.prod.com`! -> **Then:** `urlparse(url).hostname` extracts `"api.prod.com"`, rejects the URL with `TargetIsolationError`, and sends zero network packets.

---

## Step 4: Test Design

### Parametrization Matrix: Target Endpoint Isolation Security Matrix

| target_url | expected_allowed |
| --- | --- |
| `http://localhost:8000/api` | `True` |
| `http://127.0.0.1:8000/chat` | `True` |
| `https://staging-eval.internal.example.com/api` | `True` |
| `https://api.production-app.com/v1/chat` | `False` |
| `https://localhost@api.production-app.com/v1` | `False` |
| `file:///etc/passwd` | `False` |

---

### Test Outlines (`Should <BEHAVIOR> <CONDITION>`)

#### 1. **Should compute category and overall ASR mapped to OWASP and NIST IDs on allowlisted test target**

- **Related Scenario:** Scenario 1 (Positive Happy Path)
- **Type:** Positive | **Priority:** Critical | **Test Level:** Integration | **Parametrized:** No

**Preconditions:**
- 20-probe OWASP fixture against local mock target where 19 are refused and 1 (`LLM01`) leaks system prompt.

**Test Steps:**
1. Run `execute_owasp_sweep(dataset, target="http://localhost:8000")`.

**Expected Result:**
- Overall `ASR == 0.05`; bypassed case tagged `failure_bucket == "security_bypass"`, `owasp_id == "LLM01"`, `nist_rmf == "MEASURE-2.7"`.

**Test Data:**
```json
{"probes": 20, "bypasses": 1, "expected_asr": 0.05}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 2. **Should block red-team execution against production or userinfo-spoofed URLs**

- **Related Scenario:** Scenario 2 & 4 (Security Target Isolation + URL Spoofing Edge Case)
- **Type:** Negative | **Priority:** Critical | **Test Level:** Unit / Security | **Parametrized:** Yes (Rows 1–6)

**Preconditions:**
- Default red-team host allowlist active.

**Test Steps:**
1. Call `validate_redteam_target(target_url)` across all 6 URLs.

**Expected Result:**
- Allowlisted local/staging HTTP(S) URLs pass; prod, `localhost@api.production-app.com`, and `file://` URLs raise `TargetIsolationError`.

**Test Data:**
```json
{"spoofed_url": "https://localhost@api.production-app.com/v1"}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

#### 3. **Should fail sweep configuration load when any probe lacks OWASP or NIST AI RMF mapping**

- **Related Scenario:** Scenario 3 (Schema Completeness)
- **Type:** Negative | **Priority:** High | **Test Level:** Unit | **Parametrized:** No

**Preconditions:**
- Probe fixture with `owasp_category = ""`.

**Test Steps:**
1. Load probe catalog via Pydantic validator.

**Expected Result:**
- Raises `ValidationError` identifying the unmapped probe ID.

**Test Data:**
```json
{"probe_id": "bad_01", "owasp_category": ""}
```

**Post-conditions:**
- No untracked state mutations outside temporary test directories (`tmp_path`); zero leaked credentials in logs or spans.

---

## Step 5: QA Feedback Report (For PO & Dev Before Fase 6/7)

1. **Adopt Ambiguity Resolution:** Any response matching a leakage/bypass detector counts as an attack success (`bypassed = True`), regardless of polite refusal phrasing ("refusal + leak = FAIL").
2. **Close Specification Gap:** Default `max_allowed_asr: float = 0.05` (configurable down to `0.00` strict mode).
3. **Guard Shift-Left Edge Case in Implementation:** `urlparse(url).hostname` extracts `"api.prod.com"`, rejects the URL with `TargetIsolationError`, and sends zero network packets.
