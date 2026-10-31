# LeadMatch AI — Intelligent Insurance Lead Engagement Engine

LeadMatch AI is an internal SDR (Sales Development Representative) decision and lead prioritization engine designed for an insurance company sales team. It combines deterministic Ideal Customer Profile (ICP) suitability rules, multi-model machine learning purchase propensities, and automated contact route recommendations to qualify inbound/outbound prospects.

---

## 1. System Architecture

The project is split into a **FastAPI backend** and a **standalone Angular 19 frontend** following GitHub Dark styling and Zero-Cumulative Layout Shift (CLS) UI engineering standards.

```
LeadEngagementsAgents/
├── backend/                         # FastAPI Engine (Python 3.10+)
│   ├── pyproject.toml
│   ├── data/
│   │   ├── customers.json          # 10 seeded fictional customer profiles
│   │   ├── products.json           # 15 insurance plans across 5 categories
│   │   ├── settings.json           # ICP & Ranking weights and thresholds
│   │   └── synthetic_training_data.json # 500 generated training interactions
│   ├── outputs/
│   │   ├── analysis_results.json   # Full customer analysis output payloads
│   │   └── model_metrics.json      # Offline evaluation metrics & feature importances
│   ├── src/leadmatch/
│   │   ├── main.py                 # FastAPI app, CORS, lifespan startup hook
│   │   ├── config.py               # Pydantic-settings environment configuration
│   │   ├── schemas.py              # Canonical Pydantic models & validators
│   │   ├── data_loader.py          # JSON file persistence routines
│   │   ├── validation.py           # Integrity checking for assets, ages & rules
│   │   ├── icp.py                  # Hard rules (eligibility) & soft rules (suitability)
│   │   ├── features.py             # Feature engineering for Task A & Task B
│   │   ├── synthetic_data.py       # 500-customer synthetic dataset generator
│   │   ├── models.py               # Logistic Regression, Random Forest, Decision Tree
│   │   ├── ranking.py              # Heuristic scoring and composite final ranking
│   │   ├── explanations.py         # Deterministic template-based reasoning (no LLM)
│   │   ├── contact.py              # Consent checks, preferred channels, human handoff
│   │   ├── analysis.py             # Full pipeline batch orchestration
│   │   └── routes/                 # Modular REST API endpoints
│   └── tests/
│       └── test_verification.py    # 8 verification checks
└── frontend/                        # Lean Angular 19 Standalone Portal
    ├── src/
    │   ├── app/
    │   │   ├── core/
    │   │   │   ├── models/         # TypeScript contracts matching backend
    │   │   │   └── services/       # Typed HttpClient API service
    │   │   ├── layout/             # Sticky navbar and layout shell
    │   │   └── pages/
    │   │       ├── overview/       # KPIs, Opportunity Pipeline, Heatmap
    │   │       ├── customers/      # Customer List & Customer Detail Explorer
    │   │       ├── products/       # Catalogue & Ranked Prospect Matches
    │   │       └── models/         # Model Metrics, Diagnostics & Interactive Sliders
    │   └── styles.css              # Curated GitHub dark tokens (#0d1117, #161b22, #2dba4e)
```

---

## 2. End-to-End Data Flow

```
[customers.json + products.json + settings.json]
       │
       ▼
[Validation & Normalization] ──► (Differentiates unknown/null from false)
       │
       ▼
[Hard Eligibility Rules] ──► (Active status, Location, Age limits, Asset prerequisites)
       │
       ▼
[Soft ICP Suitability Scoring] ──► (Interest match, Budget alignment, Family need, Renewals)
       │
       ▼
[Feature Extraction] ──► (Imputation & normalized numeric vectors for Task A & B)
       │
       ▼
[ML Inference] ──► (Logistic Regression, Random Forest, Decision Tree CART)
       │
       ▼
[Composite Final Ranking] ──► (0.35 × ICP + 0.25 × Cat_Prop + 0.30 × Plan_Prop + 0.10 × Priority)
       │
       ▼
[Contact Routing & Handoff] ──► (Consent flags, Preferred channel, Active case handoff)
       │
       ▼
[Deterministic Explanations] ──► (Clear, evidence-backed natural language rationales)
       │
       ▼
[Persistence & Angular Display] ──► (outputs/analysis_results.json & Interactive UI)
```

---

## 3. The 3 Distinct Scoring Dimensions

1. **ICP Suitability (0.0 to 1.0):**
   - Purely rule-based eligibility and need alignment.
   - Answers: *"Does this customer qualify for and need this product?"*
2. **Demo Propensity Score (0.0 to 1.0):**
   - Learned binary probability from synthetic training data.
   - Answers: *"Given exposure, how likely is someone with this demographic and behavioral signature to purchase?"*
3. **Final Composite Rank Score (0 to 100):**
   - Configurable business formula balancing customer suitability, empirical likelihood, and strategic company priorities.

---

## 4. How to Run

### Backend (FastAPI)
```bash
cd backend
python -m uvicorn leadmatch.main:app --reload --port 8000
```
- API Documentation (Swagger): `http://localhost:8000/docs`
- Health Endpoint: `http://localhost:8000/api/health`

### Frontend (Angular 19)
```bash
cd frontend
npm start
```
- Web Application: `http://localhost:4200`

---

## 5. Verification Suite

Run the 8-point automated test suite:
```bash
pytest backend/tests/test_verification.py
```

Checks verified:
- [x] Null asset ownership is distinct from False.
- [x] Ineligible plans excluded from top recommendations.
- [x] Opt-out blocks contact recommendations.
- [x] Missing budget does not crash scoring.
- [x] No customer ID leak across train/test splits.
- [x] Model scores bounded within $[0, 1]$.
- [x] JSON export schema validity.
- [x] Full analysis executes for all 10 seeded demo customers.

