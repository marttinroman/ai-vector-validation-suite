# Backend / Core Harness Setup — AI Vector Validation Suite (Fase 3)

> **Plan Reference:** [.prompts/fase-3-infrastructure/fase-3-plan.md](../.prompts/fase-3-infrastructure/fase-3-plan.md)  
> **Note:** Adapted from the template's `backend-setup.md` for a Python 3.11+ evaluation harness (no Supabase/Next.js frontend).

---

## 1. Package Structure (`src/avvs/`)

```text
src/
└── avvs/
    ├── __init__.py          # Package metadata (__version__)
    ├── config.py            # AVVSSettings & QualityThresholds (Pydantic v2)
    ├── schemas.py           # Canonical ERD & OpenAPI-aligned data contracts
    └── adapters/
        ├── __init__.py      # Exports RetrievedChunk, VectorStoreAdapter
        └── base.py          # Abstract interface for pgvector/QMD/Qdrant/etc.
```

---

## 2. Canonical Contracts (`src/avvs/schemas.py`)

Directly mirrors the logical ERD in [.context/SRS/architecture-specs.md](SRS/architecture-specs.md) and schemas in [.context/SRS/api-contracts.yaml](SRS/api-contracts.yaml):

- `GoldenDataset` / `GoldenCase`
- `EvalRun` / `CaseResult` / `MetricScore`
- `TrajectoryStep`
- `Scorecard`
- `TriageCluster`

---

## 3. Default Quality-Gate Thresholds (`src/avvs/config.py`)

| Metric | Field | Default Threshold |
| --- | --- | --- |
| Semantic Similarity | `semantic_similarity` | `>= 0.85` |
| Source Faithfulness | `source_faithfulness` | `>= 0.90` |
| Answer Relevance | `answer_relevance` | `>= 0.88` |
| Hallucinations | `max_hallucinations` | `== 0` |
| Judge Agreement Floor | `judge_agreement_min` | `>= 0.85` |

---

## 4. Setup & Verification

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m compileall src
```

Feature-level evaluators (`EPIC-AVVS-01`–`06`), golden datasets, and HTTP routes (if needed) belong to **Fase 4–7**.
