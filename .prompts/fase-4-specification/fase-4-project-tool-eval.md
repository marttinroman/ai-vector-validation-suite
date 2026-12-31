# Fase 4 — Project Management Tool Evaluation (`AVVS`)

> **Role:** Senior Software Development Project Manager, Scrum Master & Product Owner (2026)  
> **Scope Evaluated:** `.prompts/fase-4-specification/*` (`README.md`, `pbi-product-backlog.md`, `pbi-add-feature.md`, custom Fase 4 prompts) + Fase 1–3 outputs (`.context/idea/`, `.context/PRD/`, `.context/SRS/`, `.context/infrastructure-setup.md`).  
> **Selected Tool (#1):** **GitHub Projects v2 + GitHub Issues (`gh issue` / `gh project`)**

---

## 1. Project Context & Selection Drivers

**AI Vector Validation Suite (`AVVS`)** is an open-source (**MIT**), `$0/mo` fixed-cost, code-first evaluation and benchmarking harness spanning Python 3.11+ (`pytest`, DeepEval, RAGAS, Garak, PyRIT) and TypeScript/YAML (`Promptfoo`, Playwright MCP, GitHub Actions, Gitleaks).

Evaluating the `.prompts/fase-4-specification/` workflow reveals four hard operational requirements:
1. **Issue-Tracker-First → Local Mirror Traceability:** Sequential tracker-assigned IDs (`{ISSUE_NUM}`) must drive local `.context/PBI/` folder names (`EPIC-AVVS-{NUM}-{slug}/` and `STORY-AVVS-{NUM}-{slug}/`) without manual ID collisions.
2. **Public Portfolio & Open-Source Visibility:** Stakeholders, contributors, and hiring teams must inspect the live roadmap, epics, user stories, and linked PRs without needing an enterprise Atlassian login.
3. **Zero SaaS Lock-in & `$0/mo` Fixed Cost:** Must align with the Business Model Canvas cost structure (`$0/mo` fixed infrastructure cost).
4. **CLI / Agent-Native Automation:** Must work out-of-the-box with authenticated local CLI tooling (`gh`) already available in the workspace (whereas no Atlassian MCP server is attached).

---

## 2. Comparative Matrix: GitHub Projects v2 vs. Jira vs. Linear

| Evaluation Criterion (Weight) | GitHub Projects v2 + GitHub Issues | Jira Cloud (Atlassian + MCP) | Linear |
| --- | --- | --- | --- |
| **Public OSS & Portfolio Visibility (20%)** | **10/10** — Public board (`projects/3`) & Issues visible to anyone without login | **4/10** — Public anonymous access is clunky and restrictive on free tiers | **5/10** — Public views require third-party bridges or paid plans |
| **CI/CD & PR Native Traceability (20%)** | **10/10** — Same repo as GitHub Actions (`eval.yml`), native PR auto-close & status sync | **7/10** — Requires GitHub-for-Jira app integration + webhook maintenance | **8/10** — Clean GitHub PR sync, but external system |
| **Agent / CLI Automation (`gh` vs MCP) (20%)** | **10/10** — `gh issue` & `gh project` already authenticated with `project` + `repo` scopes | **5/10** — Template supports Atlassian MCP, but no Atlassian MCP is configured in workspace | **7/10** — GraphQL API/MCP available, requires separate token setup |
| **Cost & Vendor Lock-in Alignment (15%)** | **10/10** — `$0/mo` unlimited for public MIT repositories; co-located with code | **6/10** — Free up to 10 users, proprietary custom-field lock-in (`customfield_*`) | **6/10** — Free tier limited (250 active issues max) |
| **Custom Fields & Agile Hierarchy (15%)** | **8.5/10** — Native Issue tasklists/sub-issues, labels, milestones, Story Points & Phase fields | **10/10** — Deepest native Epic → Story → Subtask schema, custom fields, Xray TMS tie-in | **9/10** — Crisp Projects → Issues → Sub-issues & Cycles |
| **Local `.context/PBI/` Mirror Compatibility (10%)** | **9.5/10** — Sequential `#NUM` maps cleanly to `EPIC-AVVS-{NUM}-*` & `STORY-AVVS-{NUM}-*` | **10/10** — Original template baseline (`EPIC-{KEY}-{NUM}-*`) | **9/10** — Maps cleanly (`AVVS-{NUM}`), requires API key |
| **Weighted Score (100%)** | **9.70 / 10** | **6.65 / 10** | **7.15 / 10** |

---

## 3. Ranked Recommendations (Descending Order)

1. **GitHub Projects v2 + GitHub Issues (`gh issue` + `gh project`) — SELECTED (#1 — 9.70/10)**
   - **Why #1:** Co-located with the repository, GitHub Actions two-tier CI (`eval.yml`), and Pull Requests (`#1`–`#4`); zero fixed cost; 100% public (`https://github.com/users/marttinroman/projects/3`); and fully automatable right now via authenticated `gh` CLI without external SaaS accounts.
   - **Adaptation of Jira Custom Fields:** Following the fallback strategy documented in `pbi-product-backlog.md`, Gherkin Acceptance Criteria, Scope (In/Out), Business Rules, Workflow, Functional Requirement links (`FR-001`–`FR-018`), and Story Points are structured directly inside the GitHub Issue Markdown body + labels (`type:epic`, `type:story`, `mvp`, `priority:*`, `epic:AVVS-*`) + Project #3 fields.

2. **Linear — Runner-Up (#2 — 7.15/10)**
   - **When to reconsider:** Only if `AVVS` transitions into a private multi-engineer product startup needing multi-repo cycle velocity analytics, while keeping GitHub Issues for public community bug reports.

3. **Jira Cloud + Atlassian MCP / Xray — Enterprise Alternative (#3 — 6.65/10)**
   - **When to reconsider:** Only when deploying `AVVS` inside a corporate UPEX / regulated enterprise client workspace that mandates Jira custom fields (`customfield_10201`, etc.) and Xray Cloud test execution sync (`bun xray`).

---

## 4. Operational Decision for Fase 4+

- **Project Key:** `AVVS`
- **Source of Truth (Remote Tracker):** GitHub Issues in `marttinroman/ai-vector-validation-suite` + Public Board **GitHub Project #3** (`AI Vector Validation Suite — Public Roadmap`, ID `PVT_kwHOBCjHJc4Bxr4g`).
- **Local Mirror:** `.context/PBI/epic-tree.md` and `.context/PBI/epics/EPIC-AVVS-{ISSUE_NUM}-{slug}/stories/STORY-AVVS-{ISSUE_NUM}-{slug}/story.md` using the **real sequential GitHub Issue numbers** assigned at creation time.
