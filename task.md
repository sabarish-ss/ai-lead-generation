# LeadMatch AI — 150-Point Implementation Checklist

> **Architecture:** Angular 19 frontend + FastAPI backend (replaces Streamlit monolith from PROMPT.md)
> **Style:** Lean pages, GitHub dark theme, proper route segmentation, standalone components.
> **Started:** 2026-10-31

---

## Phase 1 · Project Scaffolding (001–008)

- [x] **001.** Create `backend/` directory with `src/leadmatch/` Python package layout.
- [x] **002.** Create `backend/pyproject.toml` — deps: `fastapi`, `uvicorn`, `pandas`, `numpy`, `scikit-learn`, `pydantic`, `pydantic-settings`. Python 3.10+.
- [x] **003.** Create `backend/src/leadmatch/__init__.py` (empty).
- [x] **004.** Create `backend/src/leadmatch/main.py` — FastAPI app factory, CORS middleware for `localhost:4200`, lifespan startup hook.
- [x] **005.** Create `backend/data/` directory for JSON files.
- [x] **006.** Create `backend/outputs/` directory for analysis results.
- [x] **007.** Scaffold Angular 19 app in `frontend/` — standalone, routing enabled, no SSR, skip tests. `ng new leadmatch-ui --standalone --routing --style=css --skip-tests --ssr=false`.
- [x] **008.** Verify both servers start: `uvicorn` on `:8000`, `ng serve` on `:4200`. Health endpoint `GET /api/health` returns `{"status": "ok"}`.

---

## Phase 2 · JSON Data Files (009–023)

### Customers (009–014)
- [x] **009.** Create `backend/data/customers.json` — array of 10 fictional customers matching PROMPT.md schema (customer_id, name, email, phone, profile_source, personal, declared_financial, household, assets, insurance_history, interest, contact, missing_fields).
- [x] **010.** Customer C001 — Family health interest, matching budget (age 32, Bengaluru, salaried, 10L-15L income, ₹30k budget, 2 dependants, family_cover_requested, owns_car, car renewal 30 days).
- [x] **011.** Customer C002 — Term-life interest with dependants (age 38, Delhi, salaried, 15L-20L income, 3 dependants, no car, no bike, owns_home).
- [x] **012.** Customer C003 — Car owner renewal approaching (age 28, Mumbai, salaried, 5L-10L, owns_car, renewal 15 days, small budget ₹12k). Customer C004 — Bike owner small budget (age 24, Pune, freelance, 3L-5L, owns_bike, ₹8k budget).
- [x] **013.** Customer C005 — Homeowner property cover (age 45, Chennai, business, 20L-30L, owns_home, ₹50k budget). Customer C006 — Multiple categories (age 35, Hyderabad, salaried, 10L-15L, owns_car, owns_bike, 1 dependant, interests: health+car+bike).
- [x] **014.** Customer C007 — Missing budget & assets (nulls). Customer C008 — Explicitly no car/no bike (false, false). Customer C009 — Open sales case, assigned agent. Customer C010 — Opted-out customer (opted_out: true).

### Products (015–020)
- [x] **015.** Create `backend/data/products.json` — array of 15 plans across 5 categories.
- [x] **016.** Health plans: HEALTH_5L (₹5L cover, ₹12k premium), HEALTH_10L (₹10L, ₹18k), HEALTH_20L (₹20L, ₹32k). All `family_floater`, age 18–65, ALL cities.
- [x] **017.** Term-life plans: TERM_50L (₹50L cover, ₹8k premium), TERM_1CR (₹1Cr, ₹14k), TERM_2CR (₹2Cr, ₹24k). Age 21–60, ALL cities.
- [x] **018.** Car plans: CAR_TP (third-party, ₹3k), CAR_COMP (comprehensive, ₹8k), CAR_ENH (enhanced, ₹15k). `required_asset: "car"`, age 18–70.
- [x] **019.** Bike plans: BIKE_TP (third-party, ₹1.5k), BIKE_COMP (comprehensive, ₹4k), BIKE_ENH (enhanced, ₹8k). `required_asset: "bike"`, age 18–70.
- [x] **020.** Home plans: HOME_25L (₹25L, ₹6k), HOME_50L (₹50L, ₹10k), HOME_1CR (₹1Cr, ₹18k). `required_asset: "home"`, age 21–70.

### Settings (021–023)
- [x] **021.** Create `backend/data/settings.json` — ICP weights: `interest_match: 0.30`, `budget_alignment: 0.20`, `cover_match: 0.15`, `family_need: 0.10`, `renewal_timing: 0.10`, `existing_relationship: 0.15`.
- [x] **022.** Ranking weights: `icp_score: 0.35`, `category_propensity: 0.25`, `plan_propensity: 0.30`, `company_priority: 0.10`. Fit thresholds: `high: 0.7`, `medium: 0.4`.
- [x] **023.** Additional settings: `high_priority_lead_threshold: 0.75`, `random_seed: 42`, `synthetic_training_size: 500`, `default_model: "random_forest"`.

---

## Phase 3 · Backend — Data Loading & Validation (024–033)

- [x] **024.** Create `backend/src/leadmatch/config.py` — `LeadMatchSettings(BaseSettings)` with `data_dir`, `outputs_dir`, `random_seed` from env or defaults. Use `pydantic-settings`.
- [x] **025.** Create `backend/src/leadmatch/schemas.py` — Pydantic models: `CustomerPersonal`, `DeclaredFinancial`, `Household`, `Assets`, `InsurancePolicy`, `InsuranceHistory`, `CustomerInterest`, `ContactPreferences`, `Customer`.
- [x] **026.** Add Pydantic models: `Plan` (plan_id, category, product_type, plan_name, sum_insured, illustrative_annual_premium, description, supported_cities, minimum_age, maximum_age, required_asset, active, company_priority).
- [x] **027.** Add Pydantic models: `ICPWeights`, `RankingWeights`, `FitThresholds`, `Settings`.
- [x] **028.** Add result models: `CategoryResult`, `PlanResult`, `ContactRecommendation`, `DataQuality`, `AnalysisMetadata`, `CustomerAnalysis`.
- [x] **029.** Add response models: `OverviewStats`, `HeatmapData`, `ModelMetrics`.
- [x] **030.** Create `backend/src/leadmatch/data_loader.py` — `load_customers()`, `load_products()`, `load_settings()`, `save_settings()`, `save_analysis_results()`. All read/write from JSON files.
- [x] **031.** Create `backend/src/leadmatch/validation.py` — `validate_customer(customer: Customer) → list[str]` checks: null handling (null ≠ false for assets), age range, required fields present, consistent types.
- [x] **032.** `validate_products(products: list[Plan]) → list[str]` — checks: 15 plans, 5 categories × 3, unique plan_ids, valid age ranges, positive premiums.
- [x] **033.** `validate_settings(settings: Settings) → list[str]` — checks: weights are positive, thresholds 0–1. No normalization enforcement (just report if not normalized).

---

## Phase 4 · Backend — ICP & Eligibility Engine (034–047)

- [x] **034.** Create `backend/src/leadmatch/icp.py` — `evaluate_eligibility(customer: Customer, plan: Plan) → EligibilityResult` dataclass with `status: Literal["eligible", "ineligible", "needs_information"]`, `matched_rules`, `failed_rules`, `missing_rules`.
- [x] **035.** Hard rule: inactive plan → ineligible.
- [x] **036.** Hard rule: unsupported city → ineligible (check `supported_cities`, ALL means pass).
- [x] **037.** Hard rule: age outside `minimum_age`–`maximum_age` → ineligible.
- [x] **038.** Hard rule: `required_asset == "car"` and `customer.assets.owns_car is False` → ineligible. If `None` → needs_information.
- [x] **039.** Hard rule: `required_asset == "bike"` and `customer.assets.owns_bike is False` → ineligible. If `None` → needs_information.
- [x] **040.** Hard rule: `required_asset == "home"` and `customer.assets.owns_home is False` → ineligible. If `None` → needs_information.
- [x] **041.** `calculate_icp_score(customer: Customer, plan: Plan, weights: ICPWeights) → float` — returns 0.0–1.0.
- [x] **042.** Soft factor: interest_match — 1.0 if plan.category in customer interests, else 0.0. Weight from settings.
- [x] **043.** Soft factor: budget_alignment — ratio of plan premium to customer budget. 1.0 if premium ≤ budget, scaled down otherwise. 0.5 if budget is null (not penalized).
- [x] **044.** Soft factor: cover_match — 1.0 if plan sum_insured matches requested cover for that category, scaled by ratio otherwise. 0.5 if no cover requested.
- [x] **045.** Soft factor: family_need — 1.0 if family_cover_requested and plan is family_floater. 0.5 default.
- [x] **046.** Soft factor: renewal_timing — 1.0 if renewal_due_days ≤ 30 for matching category. 0.7 if ≤ 60. 0.0 otherwise.
- [x] **047.** Soft factor: existing_relationship — 0.8 if existing customer with same category policy. 0.3 if existing customer different category. 0.0 if new. **Compute fit label**: High (≥0.7), Medium (≥0.4), Low (<0.4). **Compute data_completeness**: fraction of non-null relevant fields.

---

## Phase 5 · Backend — Feature Engineering (048–055)

- [x] **048.** Create `backend/src/leadmatch/features.py` — `build_category_features(customer: Customer, category: str, settings: Settings) → dict[str, float]`.
- [x] **049.** Features: `has_interest` (binary), `budget_ratio` (premium/budget or -1), `age_normalized` (0–1 in range), `has_dependants` (binary), `dependants_count`, `family_cover_flag`, `is_existing_customer`, `has_renewal_in_category` (binary), `renewal_days_normalized`.
- [x] **050.** Features: `income_band_ordinal` (map bands to 1–6, -1 if null), `employment_type_encoded` (salaried=1, business=0.7, freelance=0.5, null=0.3), `city_tier` (metro=1, other=0.5).
- [x] **051.** `build_plan_features(customer: Customer, plan: Plan, settings: Settings) → dict[str, float]` — all category features + `cover_ratio` (sum_insured / requested_cover), `premium_to_budget_ratio`, `company_priority`, `plan_tier_ordinal` (basic=1, mid=2, premium=3).
- [x] **052.** Handle all null values: use -1 or 0.5 sentinel, never crash. Document sentinel choices.
- [x] **053.** `get_feature_names(task: Literal["category", "plan"]) → list[str]` — returns ordered feature name list for each task.
- [x] **054.** Verify: no customer_id, name, email, phone in features. No outcome-generation intermediates.
- [x] **055.** Verify: features are deterministic given the same input.

---

## Phase 6 · Backend — Synthetic Data Generation (056–065)

- [x] **056.** Create `backend/src/leadmatch/synthetic_data.py` — `generate_synthetic_dataset(seed: int, size: int, products: list[Plan]) → dict` with `category_examples` and `plan_examples`.
- [x] **057.** Generate 500 synthetic customers with randomized: age (18–70), city (pool of 10), occupation (pool of 8), employment_type, income_band, budget, dependants, assets, interests, contact prefs.
- [x] **058.** For each synthetic customer, create 5 category examples (one per category) with features + binary `purchased` outcome.
- [x] **059.** Generate `purchased` from a noisy logistic function of: interest_match, budget_alignment, age_fit, family_need + Gaussian noise (σ=0.3). NOT a copy of heuristic score.
- [x] **060.** For each synthetic customer, create a sampled set of plan-exposure examples (3–8 plans) with features + binary `purchased_plan` outcome.
- [x] **061.** `purchased_plan` generated from: cover_ratio, premium_ratio, company_priority, plan_tier + noise. Conditional on category interest.
- [x] **062.** Ensure fixed seed (`np.random.default_rng(seed)`) for reproducibility.
- [x] **063.** Exclude identifiers from features in the saved data.
- [x] **064.** Save to `backend/data/synthetic_training_data.json` — structure: `{"category_examples": [...], "plan_examples": [...], "metadata": {"seed": 42, "n_customers": 500, "generated_at": "ISO"}}`.
- [x] **065.** Verify: print class balance for both tasks after generation.

---

## Phase 7 · Backend — ML Models (066–080)

- [x] **066.** Create `backend/src/leadmatch/models.py` — `ModelManager` class that holds fitted pipelines in memory.
- [x] **067.** `train_all_models(training_data, seed) → ModelManager` — trains on synthetic data, caches pipelines.
- [x] **068.** Preprocessing pipeline: `ColumnTransformer` with `SimpleImputer(strategy="median")` for numeric, `SimpleImputer(strategy="constant", fill_value=-1)` for encoded categoricals.
- [x] **069.** Train Logistic Regression (category task) — `Pipeline([("preprocess", preprocessor), ("clf", LogisticRegression(max_iter=1000, random_state=seed))])`.
- [x] **070.** Train Random Forest (category task) — `RandomForestClassifier(n_estimators=100, max_depth=8, random_state=seed)`.
- [x] **071.** Train Decision Tree (category task) — `DecisionTreeClassifier(max_depth=6, random_state=seed)`. Document: this is CART, not J48.
- [x] **072.** Repeat 069–071 for plan task (separate pipelines, separate features).
- [x] **073.** Split by `customer_id` — `GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)`. Same split for all models.
- [x] **074.** `evaluate_model(model, X_test, y_test) → dict` — compute ROC-AUC, precision, recall, F1, Brier score, confusion matrix. Handle undefined metrics gracefully (e.g., single-class test sets).
- [x] **075.** Store per-model, per-task metrics in `ModelMetrics` dataclass.
- [x] **076.** `predict_category_propensity(customer, category, model_name) → float` — returns 0.0–1.0 probability from the named model. Clamp to [0, 1].
- [x] **077.** `predict_plan_propensity(customer, plan, model_name) → float` — same for plan task.
- [x] **078.** `get_feature_importance(model_name, task) → dict[str, float]` — Random Forest `.feature_importances_`, Logistic Regression `.coef_`, Decision Tree `.feature_importances_`.
- [x] **079.** Save metrics to `backend/outputs/model_metrics.json`.
- [x] **080.** Ensure models train fast enough (<10s total). Use modest hyperparameters, no grid search.

---

## Phase 8 · Backend — Ranking & Scoring (081–090)

- [x] **081.** Create `backend/src/leadmatch/ranking.py` — `calculate_heuristic_score(customer, plan, icp_score, settings) → float` — weighted formula from ICP, preference alignment, company priority. Separate from ML scores.
- [x] **082.** `calculate_final_rank_score(icp_score, category_propensity, plan_propensity, company_priority, weights) → float` — `0.35 × icp + 0.25 × cat_prop + 0.30 × plan_prop + 0.10 × company_priority`.
- [x] **083.** For heuristic-only mode: use separate formula. Do NOT populate ML probability fields with heuristic values — use `null`.
- [x] **084.** Exclude ineligible plans from actionable recommendations.
- [x] **085.** Put `needs_information` plans in a separate section.
- [x] **086.** Flag existing exact coverage to avoid duplicate pitching (check `insurance_history.existing_policies`).
- [x] **087.** Open sales case → recommend handoff to existing owner.
- [x] **088.** Opted-out customer → no contact action, no ranking.
- [x] **089.** `rank_plans_for_customer(customer, plans, model_name, settings, model_manager) → list[PlanResult]` — sorted by final_rank_score descending.
- [x] **090.** `rank_categories_for_customer(customer, categories, model_name, settings, model_manager) → list[CategoryResult]` — use category fit and category propensity directly, not averaged plan scores.

---

## Phase 9 · Backend — Explanations & Contact (091–098)

- [x] **091.** Create `backend/src/leadmatch/explanations.py` — `generate_plan_explanation(customer, plan, plan_result) → str` — deterministic template. No LLM.
- [x] **092.** Explain: why customer fits, why category relevant, why plan ranks above alternatives, budget/cover impact, company priority influence, unknowns.
- [x] **093.** Label separately: rule-based reasons vs. model propensity score vs. global feature importance.
- [x] **094.** `generate_summary(customer, top_recommendations) → str` — one-paragraph summary of the customer's top matches.
- [x] **095.** Create `backend/src/leadmatch/contact.py` — `recommend_contact(customer) → ContactRecommendation`.
- [x] **096.** Logic: check `opted_out` → no channel. Check `preferred_channel` + permission flags + available details. Rank: preferred > email > whatsapp > phone.
- [x] **097.** `determine_handoff(customer) → dict` — check `open_sales_case` and `assigned_agent`. Return `human_handoff: bool`, `handoff_reason: str`.
- [x] **098.** Return full `ContactRecommendation`: `recommended_channel`, `channel_reason`, `human_handoff`, `handoff_reason`.

---

## Phase 10 · Backend — Analysis Orchestration (099–105)

- [x] **099.** Create `backend/src/leadmatch/analysis.py` — `analyze_customer(customer, products, settings, model_manager, model_name) → CustomerAnalysis`.
- [x] **100.** Orchestrate: validate → compute ICP for all 15 plans → compute features → predict propensities → rank → explain → contact recommendation → assemble `CustomerAnalysis`.
- [x] **101.** `analyze_all_customers(customers, products, settings, model_manager, model_name) → list[CustomerAnalysis]`.
- [x] **102.** Compute `data_quality` per customer: completeness (fraction of non-null fields), missing_fields list, conflicting_fields list.
- [x] **103.** Attach `analysis_metadata`: generated_at (ISO), model name, random_seed, synthetic_demo=true, settings_snapshot.
- [x] **104.** Build `top_recommendations`: top 3 eligible plans by final_rank_score.
- [x] **105.** Save all results to `backend/outputs/analysis_results.json`. Ensure JSON values match what API returns.

---

## Phase 11 · Backend — FastAPI Routes (106–120)

- [x] **106.** Create `backend/src/leadmatch/routes/` package with `__init__.py`.
- [x] **107.** `routes/health.py` — `GET /api/health` → `{"status": "ok", "version": "0.1.0"}`.
- [x] **108.** `routes/customers.py` — `GET /api/customers` → list of customer summaries (id, name, city, fit_summary). `GET /api/customers/{customer_id}` → full customer JSON.
- [x] **109.** `routes/products.py` — `GET /api/products` → list of all 15 plans. `GET /api/products/{plan_id}` → single plan JSON.
- [x] **110.** `routes/settings.py` — `GET /api/settings` → current settings. `PUT /api/settings` → update & validate. `POST /api/settings/reset` → restore defaults.
- [x] **111.** `routes/analysis.py` — `POST /api/analyze` → run analysis for all customers with body `{"model_name": "random_forest"}`. Return results.
- [x] **112.** `GET /api/analysis/results` → cached analysis results (or 404 if not yet run). `GET /api/analysis/results/{customer_id}` → single customer analysis.
- [x] **113.** `routes/overview.py` — `GET /api/overview/stats` → OverviewStats (customer count, category count, plan count, high-fit count, needs-info count, no-channel count).
- [x] **114.** `GET /api/overview/heatmap` → customer-by-category fit matrix data.
- [x] **115.** `GET /api/overview/priorities` → prioritised customer-plan table (sorted by final_rank_score).
- [x] **116.** `routes/models.py` — `GET /api/models/metrics` → all model metrics (per model, per task). `GET /api/models/feature-importance/{model_name}` → feature importance dict.
- [x] **117.** `routes/downloads.py` — `GET /api/downloads/customers` → customers.json file. `GET /api/downloads/products` → products.json. `GET /api/downloads/analysis` → analysis_results.json. `GET /api/downloads/metrics` → model_metrics.json. `GET /api/downloads/customer/{id}` → single customer analysis JSON.
- [x] **118.** Wire all routers into `main.py` with `app.include_router(router, prefix="/api")`.
- [x] **119.** Add lifespan startup: load data, generate synthetic data if missing, train models, cache in `app.state`.
- [x] **120.** Add global exception handler returning structured `{"error": str, "detail": str}`.

---

## Phase 12 · Frontend — Angular Setup (121–128)

- [x] **121.** Configure Angular `environment.ts` — `apiUrl: "http://localhost:8000/api"`.
- [x] **122.** Create `src/app/core/services/api.service.ts` — typed HttpClient wrapper for all backend endpoints. Methods: `getCustomers()`, `getCustomer(id)`, `getProducts()`, `getProduct(id)`, `getSettings()`, `updateSettings(s)`, `resetSettings()`, `runAnalysis(model)`, `getAnalysisResults()`, `getCustomerAnalysis(id)`, `getOverviewStats()`, `getHeatmap()`, `getPriorities()`, `getModelMetrics()`, `getFeatureImportance(model)`.
- [x] **123.** Create `src/app/core/models/` — TypeScript interfaces mirroring backend schemas: `Customer`, `Plan`, `Settings`, `CustomerAnalysis`, `PlanResult`, `CategoryResult`, `OverviewStats`, `ModelMetrics`, `ContactRecommendation`.
- [x] **124.** Set up Angular routing in `app.routes.ts` — 4 routes: `/overview` (default), `/customers`, `/customers/:id`, `/products`, `/products/:planId`, `/models`.
- [x] **125.** Create `src/app/layout/` — `NavbarComponent` (standalone) with links to all 4 pages. Lean horizontal nav, GitHub dark theme (`#0d1117` bg, `#f0f6fc` text, `#2dba4e` active).
- [x] **126.** Create `src/app/layout/app-shell.component.ts` — wraps navbar + `<router-outlet>`. Minimal full-height layout.
- [x] **127.** Install minimal CSS reset. Use Tailwind CSS or hand-written CSS variables for the dark theme. No Material, no PrimeNG, no heavy UI libraries.
- [x] **128.** Verify: `ng serve` compiles, routes work, navbar renders, API service injectable.

---

## Phase 13 · Frontend — Pages & Components (129–142)

### Overview Page (129–132)
- [x] **129.** Create `src/app/pages/overview/overview.component.ts` — standalone component. On init, call `getOverviewStats()` and `getPriorities()`.
- [x] **130.** Render stat cards: total customers, categories, plans, high-fit count, needs-info count, no-channel count.
- [x] **131.** Render priority table: columns = Customer, Category, Plan, Eligibility, ICP Score, Propensity, Final Score, Contact, Reason. Allow filtering by category and fit.
- [x] **132.** Add "Analyse All Customers" button → calls `runAnalysis(selectedModel)`. Show loading spinner. Model selector dropdown (heuristic, logistic_regression, random_forest, decision_tree).

### Customer Explorer (133–136)
- [x] **133.** Create `src/app/pages/customers/customer-list.component.ts` — table of 10 customers with id, name, city, occupation, fit summary. Click → navigate to `/customers/:id`.
- [x] **134.** Create `src/app/pages/customers/customer-detail.component.ts` — loads customer profile + analysis. Shows: profile summary card, missing fields, existing policies, contact preferences.
- [x] **135.** Render category scores as horizontal bar chart (pure CSS or minimal SVG). Show all plan comparisons in a sortable table. Top 3 eligible recommendations highlighted.
- [x] **136.** Show needs-information plans separately. Show ineligible plans with reasons (collapsed). Contact recommendation card. JSON download buttons.

### Product Explorer (137–139)
- [x] **137.** Create `src/app/pages/products/product-list.component.ts` — grouped by category (5 groups). Click plan → navigate to `/products/:planId`.
- [x] **138.** Create `src/app/pages/products/product-detail.component.ts` — shows plan JSON, matching criteria, ranked customer list for this plan.
- [x] **139.** Show explanations for top matches. "For this product, which customers should our team prioritise, and why?"

### Model Comparison (140–142)
- [x] **140.** Create `src/app/pages/models/model-comparison.component.ts` — tabs or sections for each model. Show category-task metrics table and plan-task metrics table.
- [x] **141.** Render confusion matrix as a 2×2 styled grid per model. Show feature importance as horizontal bar chart for Random Forest.
- [x] **142.** Brief disclaimer text: "Trained on synthetic data. Outputs are uncalibrated demo propensity scores." Model selector to re-run analysis and compare recommendations.

---

## Phase 14 · Frontend — Integration & Polish (143–148)
- [x] **143.** Wire "Analyse All Customers" on overview → `POST /api/analyze` → reload stats + priorities.
- [x] **144.** Wire settings sidebar/panel: edit ICP weights and ranking weights → `PUT /api/settings` → re-analyse. "Reset defaults" button.
- [x] **145.** If analysis hasn't run, show a clear CTA on all pages instead of empty/broken state: "Run analysis to see results."
- [x] **146.** Add JSON download buttons on customer detail, product detail, and overview: profile JSON, analysis JSON, all analyses, product catalogue, model metrics.
- [x] **147.** Responsive layout: single column on mobile, 2-column on desktop for detail pages. Consistent spacing and typography.
- [x] **148.** Error handling: show toast/banner on API errors. Loading states for all async operations.

---

## Phase 15 · Verification & README (149–150)

- [x] **149.** Verify all 8 checks from PROMPT.md §15: (a) null ownership ≠ false, (b) ineligible plans not in top recommendations, (c) opt-out blocks contact, (d) missing budget doesn't crash, (e) no customer ID leak across train/test, (f) model scores 0–1, (g) JSON export valid, (h) full analysis runs for all 10 customers.
- [x] **150.** Create `README.md` — what the demo does, architecture (Angular + FastAPI), data flow, JSON structure, synthetic data generation, two prediction targets, ICP vs propensity vs ranking, how to run (`uvicorn` + `ng serve`), how to reset data, what is mocked, limitations.

---

> **Execution rule:** Complete each point top-to-bottom. Mark `- [x]` on completion. Do not skip ahead. Backend before frontend. Data before logic. Logic before routes. Routes before UI.

