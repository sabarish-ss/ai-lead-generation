You are a Python developer and data scientist. Build a small, working hackathon demo called **LeadMatch AI**.

This is an internal tool for an insurance company’s sales team. Employees should be able to inspect customer profiles, compare customers against products, and understand what to recommend and why.

**Optimise for a quick, explainable demo—not a production system.**

Do not stop at a plan. Build and run the application.

## 1. Strict scope

Use:

- Python.
- Streamlit for the entire interface.
- pandas and numpy.
- scikit-learn for machine learning.
- Plotly for charts.
- Local JSON files for all business data and results.

Do not use:

- Any database.
- FastAPI or a separate backend server.
- React or a separate frontend.
- Authentication.
- Cloud deployment.
- Real enrichment APIs.
- Scraping.
- Email or WhatsApp sending.
- Docker, queues, or agent frameworks.
- Elaborate styling.
- An LLM dependency.

The Python modules are the backend. Streamlit is the interface.

**Do not implement ingestion.** Assume customer enrichment is already complete. Read the customer profiles directly from a local JSON file.

The application must work offline after dependencies are installed.

## 2. Main questions the demo must answer

From the company employee’s perspective:

1. Who is this customer?
2. What information do we have about them?
3. Which insurance products fit them?
4. Which plans within those products fit best?
5. What are their demo purchase-propensity scores?
6. Why did a product or plan receive that score?
7. What information is missing?
8. Which customers should our sales team prioritise?
9. Which permitted contact channel should we use?
10. Can I inspect and download all underlying JSON?

## 3. Architecture

Implement this simple structure:

leadmatch-ai/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   ├── customers.json
│   ├── products.json
│   ├── settings.json
│   └── synthetic_training_data.json
├── outputs/
│   ├── analysis_results.json
│   └── model_metrics.json
└── src/
    ├── data_loader.py
    ├── validation.py
    ├── synthetic_data.py
    ├── features.py
    ├── icp.py
    ├── models.py
    ├── ranking.py
    ├── explanations.py
    └── analysis.py

Keep modules small. Combine modules if that makes the implementation simpler.

### Data flow

customers.json + products.json + settings.json
→ validate and normalise
→ construct customer-category and customer-plan features
→ apply eligibility and ICP rules
→ calculate heuristic and ML scores
→ rank products and plans
→ recommend a permitted contact route
→ generate evidence-based explanations
→ save analysis_results.json
→ display tables, charts, and JSON in Streamlit.

Train models from synthetic_training_data.json and cache fitted pipelines in memory using Streamlit caching.

No model registry or model deployment infrastructure is needed.

All customer information, catalogue data, settings, generated training examples, results, and metrics must be accessible as JSON.

## 4. Demo customer data

Create **at least 10 fictional customers** with sufficiently different profiles to demonstrate different recommendations.

Use fictitious names and example.test email addresses.

Assume profiles have already been enriched. Include a source label such as:

"profile_source": "mock_enriched_profile"

Do not claim that a real provider supplied these records.

### Customer JSON structure

Use a structure similar to:

{
  "customer_id": "C001",
  "name": "Arun Demo",
  "email": "arun@example.test",
  "phone": null,
  "profile_source": "mock_enriched_profile",
  "personal": {
    "age": 32,
    "city": "Bengaluru",
    "occupation": "Software Engineer",
    "employment_type": "salaried"
  },
  "declared_financial": {
    "annual_income_band": "10L-15L",
    "annual_insurance_budget": 30000,
    "source": "mock_customer_disclosure"
  },
  "household": {
    "dependants_count": 2,
    "family_cover_requested": true
  },
  "assets": {
    "owns_car": true,
    "owns_bike": false,
    "owns_home": null
  },
  "insurance_history": {
    "existing_customer": true,
    "existing_policies": [
      {
        "category": "car",
        "provider": "Our Demo Insurer",
        "plan_id": "CAR_BASIC",
        "renewal_due_days": 30
      }
    ],
    "competitor_policies": [],
    "open_sales_case": false,
    "assigned_agent": null
  },
  "interest": {
    "categories": ["health", "term_life"],
    "requested_cover": {
      "health": 1000000,
      "term_life": 10000000
    },
    "enquiry": "Interested in family health insurance."
  },
  "contact": {
    "preferred_channel": "email",
    "email_allowed": true,
    "whatsapp_allowed": false,
    "phone_allowed": false,
    "opted_out": false
  },
  "missing_fields": ["assets.owns_home"]
}

Adjust the schema if needed, but preserve the information and maintain consistent types.

### Important data rules

- Unknown values must remain null.
- Unknown asset ownership is different from false.
- Income and budget are explicitly synthetic customer disclosures.
- Do not infer financial stability from occupation.
- Do not include medical conditions or invented credit scores.
- Competitor policy usage must be an explicit mock disclosure.
- Every customer must have a readable full JSON profile.

### Required customer scenarios

Include:

1. Family health interest with a matching budget.
2. Term-life interest and dependants.
3. Car owner with renewal approaching.
4. Bike owner with a small budget.
5. Homeowner interested in property cover.
6. Customer with multiple relevant product categories.
7. Customer missing budget and asset information.
8. Customer explicitly not owning a car or bike.
9. Existing customer with an open sales case.
10. Opted-out customer.

## 5. Product catalogue

Create exactly **five top-level insurance categories**:

1. Health.
2. Term life.
3. Car.
4. Bike.
5. Home/property.

Create **three plans per category**, giving 15 plans in total.

Example variants:

| Category | Plans |
|---|---|
| Health | ₹5 lakh, ₹10 lakh, ₹20 lakh cover |
| Term life | ₹50 lakh, ₹1 crore, ₹2 crore cover |
| Car | Third-party, Comprehensive, Enhanced |
| Bike | Third-party, Comprehensive, Enhanced |
| Home/property | ₹25 lakh, ₹50 lakh, ₹1 crore cover |

For car and bike plans, use fictional illustrative cover values where appropriate. Do not imply fixed universal insured values for real motor products.

Each plan must include:

{
  "plan_id": "HEALTH_10L",
  "category": "health",
  "product_type": "family_floater",
  "plan_name": "Demo Family Health 10L",
  "sum_insured": 1000000,
  "illustrative_annual_premium": 18000,
  "description": "Fictional family health cover for demonstration.",
  "supported_cities": ["ALL"],
  "minimum_age": 18,
  "maximum_age": 65,
  "required_asset": null,
  "active": true,
  "company_priority": 0.8
}

All premiums and rules are fictional demo values.

Keep plan criteria in JSON rather than scattering business rules throughout the code.

## 6. Settings JSON

Create settings.json containing:

- ICP weights.
- Fit thresholds.
- Ranking weights.
- Company priorities.
- High-priority lead threshold.
- Random seed.
- Synthetic training size.
- Default model.

Make the main weights editable through a small Streamlit sidebar.

Validate weights and explain whether they are normalised.

Provide “Apply and re-analyse” and “Reset defaults” actions.

Persist explicitly saved settings to JSON.

## 7. ICP: suitability before prediction

Evaluate each customer against all five categories and all 15 plans.

Produce:

- ICP score from 0 to 1.
- Fit label: High, Medium, Low.
- Eligibility: eligible, ineligible, needs_information.
- Matched criteria.
- Failed criteria.
- Missing criteria.
- Data completeness.

### Hard rules

Examples:

- Inactive plan → ineligible.
- Unsupported location → ineligible.
- Explicitly no car → car plans ineligible.
- Explicitly no bike → bike plans ineligible.
- Explicitly no home → homeowner-specific plans ineligible.
- Missing required asset ownership → needs_information.
- Outside a plan’s fictional age range → ineligible.

### Soft rules

Examples:

- Stated category interest.
- Requested cover alignment.
- Declared annual premium budget.
- Family-cover preference.
- Renewal timing.
- Existing relevant relationship.

Do not count missing information as a confirmed mismatch.

Show both fit and completeness so employees can distinguish:

“Low fit” from “Not enough information.”

The product recommendation is not an underwriting decision.

## 8. Data science: keep it real but small

Implement:

1. Weighted heuristic baseline.
2. Logistic Regression.
3. Random Forest Classifier.
4. Decision Tree Classifier.

I previously mentioned a “JEV classifier,” but the name is uncertain. Do not invent that model. Use the scikit-learn Decision Tree baseline and document that it is CART, not J48.

Keep training fast enough for a local demo.

### Why separate synthetic training data is needed

The 10 visible customers are for demonstration, not sufficient training data.

Generate a separate reproducible synthetic dataset with approximately:

- 500 training customers.
- Five category examples per training customer.
- A sampled set of plan-exposure examples.

Save the generated records to synthetic_training_data.json.

Use a fixed seed.

Generate purchase outcomes from a noisy synthetic process using plausible inputs such as interest, budget alignment, cover preference, and renewal timing.

Do not make the target an exact copy of the heuristic score.

Do not use identifiers, names, email, phone, or outcome-generation intermediates as features.

Keep post-purchase data out of prediction inputs.

### Two predictive tasks

#### Task A: Category propensity

Predict:

“Purchase in this insurance category within 90 days.”

Use customer-category pairs and binary classification.

A customer can buy multiple categories. Category scores must not be forced to sum to one.

#### Task B: Plan propensity

Predict:

“Purchase this plan within 90 days, given that the plan was presented.”

Use customer-plan exposure examples.

Rank plans within each category.

Do not multiply category and plan outputs and call the result a purchase probability.

### Model output language

Display model outputs as:

“Demo propensity score”

They are learned from synthetic data and are not validated real-world purchase probabilities.

Keep ICP fit, propensity, and final ranking clearly separate.

### Training and evaluation

- Split by customer ID so one customer cannot appear in both training and testing.
- Use the same held-out split when comparing models.
- Use fixed, modest hyperparameters.
- Avoid extensive tuning.
- Use proper preprocessing pipelines.
- Handle missing numeric and categorical values.

Report:

- ROC-AUC.
- Precision.
- Recall.
- F1.
- Brier score.
- Confusion matrix.

Handle undefined metrics gracefully.

Evaluate models separately for category and plan tasks.

No calibration subsystem is required for this hackathon. State that the outputs are uncalibrated synthetic demo scores.

## 9. Heuristic and final ranking

Calculate an explainable heuristic score for every customer-product pair.

Show each component and its contribution.

For ML mode, use a configurable final ranking formula such as:

final_rank_score =
  0.35 × icp_score +
  0.25 × category_propensity +
  0.30 × plan_propensity +
  0.10 × company_priority

This is a ranking score, not a probability.

For heuristic-only mode, use a separate documented formula based on ICP, preference alignment, and company priority. Do not populate ML probability fields with heuristic values.

Rules:

- Exclude ineligible plans from actionable recommendations.
- Put needs-information plans in a separate section.
- Company priority cannot override eligibility.
- Existing exact coverage should be flagged to avoid duplicate pitching.
- An open case should recommend handoff to the existing owner.
- An opted-out customer receives no contact action.

Calculate category summaries transparently. For example, use category fit and category propensity directly; do not silently average incompatible plan scores.

## 10. Contact recommendation

Keep this part heuristic-only to avoid expanding the hackathon scope.

Recommend among:

- Email.
- WhatsApp.
- Phone.
- No permitted channel.

Use:

- Explicit preference.
- Available contact details.
- Permission flags.
- Opt-out status.

Human handoff is a separate field.

Return:

{
  "recommended_channel": "email",
  "channel_reason": "Email is permitted and is the customer's preference.",
  "human_handoff": true,
  "handoff_reason": "Existing open sales case."
}

Do not send any messages.

Do not build a channel-response classifier for this MVP.

## 11. Explanations

Use deterministic templates. No LLM is required.

For each recommendation, explain:

- Why the customer fits.
- Why this category is relevant.
- Why this plan ranks above alternatives.
- How budget and requested cover affected the result.
- Whether company priority influenced ranking.
- What remains unknown.

Example:

“Health insurance ranks highly because the customer explicitly requested family cover. The ₹10 lakh plan matches their requested cover and its illustrative annual premium is within their declared budget. The ₹20 lakh plan is more expensive and exceeds their stated cover preference.”

Do not say these reasons explain the Random Forest’s internal decision unless you actually compute an appropriate local explanation.

Label separately:

- Rule-based recommendation reasons.
- Model propensity score.
- Global feature importance.

A simple feature-importance chart is sufficient. SHAP is optional and should not delay delivery.

## 12. Streamlit interface

Use a simple wide layout. Prioritise readable data, charts, and JSON over styling.

Create four tabs.

### Tab 1: Company overview

Show:

- Number of customers.
- Number of categories and plans.
- High-fit customer count.
- Customers needing more information.
- Customers with no permitted contact channel.

Charts:

1. Customer-by-category heatmap.
2. Top recommended categories bar chart.
3. Fit distribution chart.

Include a table of prioritised customer-plan opportunities.

Columns:

- Customer.
- Category.
- Plan.
- Eligibility.
- ICP score.
- Demo propensity score.
- Final ranking score.
- Contact route.
- Main reason.

Allow filtering by customer, category, and fit.

### Tab 2: Customer explorer

Select one of the 10 customers.

Display:

- Profile summary.
- Full customer JSON using st.json.
- Missing fields.
- Existing policies.
- Preferences.
- Contact permissions.

Below the profile, show:

- Five category scores in a bar chart.
- All plan comparisons in a table.
- Top three eligible recommendations.
- Needs-information plans.
- Ineligible plans and reasons.
- Contact recommendation.
- Human handoff decision.

Add JSON download buttons.

### Tab 3: Product explorer

Select a category or plan.

Show:

- Full product JSON.
- Relevant matching criteria.
- Ranked customers.
- Score comparison chart.
- Explanations for the top matches.

This tab must answer:

“For this product, which customers should our team prioritise, and why?”

### Tab 4: Model comparison

Show:

- Heuristic, Logistic Regression, Random Forest, and Decision Tree options.
- Category-task metrics.
- Plan-task metrics.
- Confusion matrix.
- Random Forest global feature importance.
- Brief explanation of synthetic-data limitations.

Allow the employee to compare how recommendations change by model.

Do not retrain models on every widget interaction.

## 13. Complete customer analysis JSON

For every customer, produce one complete analysis object:

{
  "customer_id": "C001",
  "customer_profile": {},
  "analysis_metadata": {
    "generated_at": "ISO_TIMESTAMP",
    "model": "random_forest",
    "random_seed": 42,
    "synthetic_demo": true,
    "settings_snapshot": {}
  },
  "data_quality": {
    "completeness": 0.85,
    "missing_fields": [],
    "conflicting_fields": []
  },
  "category_results": [],
  "plan_results": [],
  "top_recommendations": [],
  "contact_recommendation": {},
  "human_handoff": {},
  "summary": ""
}

Each plan result should include:

- Product and plan identity.
- Eligibility.
- ICP score and fit.
- Category propensity, where applicable.
- Plan propensity, where applicable.
- Heuristic score.
- Company priority.
- Final ranking score.
- Score components.
- Supporting customer fields.
- Matched, failed, and missing rules.
- Readable explanation.

Use null for unavailable model outputs.

Persist all customer analyses in outputs/analysis_results.json.

Ensure the JSON values match the charts and tables. The interface and exports must use the same analysis result objects.

Support:

- Download selected customer profile.
- Download selected customer’s full analysis.
- Download all analyses.
- Download product catalogue.
- Inspect model metrics JSON.

## 14. Demo workflow

The application must support this complete walkthrough:

1. Open the application.
2. View the 10 seeded customers.
3. Select a customer.
4. Inspect their full JSON profile.
5. Run or view analysis against five categories and 15 plans.
6. View category ranking.
7. Inspect plan ranking within a category.
8. Read the recommendation reasons.
9. Switch between heuristic and ML models.
10. Inspect model metrics.
11. Select a product and see its best-matching customers.
12. Adjust company priorities and re-analyse.
13. Download the full result as JSON.

Provide one “Analyse all customers” button.

If analysis has not run yet, show a clear action rather than an empty or broken page.

## 15. Minimal verification

Add a small set of meaningful checks covering:

- Unknown ownership differs from false.
- Ineligible plans cannot become top actionable recommendations.
- Opt-out blocks contact recommendations.
- Missing budget does not crash scoring.
- Customer IDs do not overlap across training and testing.
- Model scores stay within 0–1.
- JSON export is valid.
- The full analysis runs for all 10 demo customers.

Verify the app starts successfully.

Do not spend time building an extensive testing framework.

## 16. README

Explain:

- What the demo does.
- Architecture and data flow.
- JSON file structure.
- How synthetic training data is generated.
- The two prediction targets.
- Difference between ICP fit, propensity, and ranking.
- How to run the app.
- How to reset generated data and results.
- What is mocked.
- Limitations.

Provide a simple startup command:

streamlit run app.py

On first run, generate missing demo files and train/cache the models automatically. Keep this fast and show progress.

## 17. Implementation priorities

Build in this order:

1. JSON customer and product data.
2. Eligibility and ICP matching.
3. Working customer/product explorer.
4. Synthetic data generation and classifiers.
5. Charts and model comparison.
6. Full JSON analysis exports.
7. Small verification checks and README.

If time becomes constrained, simplify visual styling and optional charts. Preserve the end-to-end workflow and data science components.

Do not add features outside this scope.

Begin with a short architecture checklist, then implement the working demo immediately.