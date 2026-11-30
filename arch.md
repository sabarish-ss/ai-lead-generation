# LeadMatch AI Scoring Architecture

This document describes the scoring flow implemented in the backend. The system keeps eligibility, suitability, propensity, ranking, and contact permission as separate decisions.

## 1. End-to-end architecture

```text
Customer JSON          Product JSON          Settings JSON
     │                      │                      │
     └──────────────────────┼──────────────────────┘
                            ▼
                  Customer × Plan pairs
                            │
          ┌─────────────────┼──────────────────┐
          ▼                 ▼                  ▼
 ┌────────────────┐ ┌────────────────┐ ┌────────────────┐
 │ Hard rules     │ │ ICP rules      │ │ ML features    │
 │ Can we offer?  │ │ Does it fit?   │ │ Purchase signal│
 └───────┬────────┘ └───────┬────────┘ └───────┬────────┘
         ▼                  ▼                  ▼
 Eligibility status    ICP score         Category propensity
 eligible /            High/Medium/Low   Plan propensity
 needs_information /                       │
 ineligible                │               │
                           ▼               │
                  ┌─────────────────┐      │
                  │ Heuristic score │      │
                  └────────┬────────┘      │
                           └───────┬───────┘
                                   ▼
                         Selected scoring mode
                      ┌────────────┴────────────┐
                      ▼                         ▼
               Heuristic mode               ML mode
               final = heuristic      weighted ML composite
                      └────────────┬────────────┘
                                   ▼
                           Eligibility gate
                      ┌────────────┼────────────┐
                      ▼            ▼            ▼
                  Actionable   Verify data    Excluded
                                   │
                                   ▼
                      Explanations + contact route
                                   │
                                   ▼
                         Analysis results JSON
```

## 2. Hard eligibility flow

```text
Customer × Plan
      │
      ▼
Is the plan active? ──No──────────────────────────────► INELIGIBLE
      │ Yes
      ▼
Is the city known? ──No───────────────────────────────► NEEDS_INFORMATION
      │ Yes
      ▼
Is the city supported? ──No───────────────────────────► INELIGIBLE
      │ Yes
      ▼
Is age known? ──No────────────────────────────────────► NEEDS_INFORMATION
      │ Yes
      ▼
Is age within plan range? ──No────────────────────────► INELIGIBLE
      │ Yes
      ▼
Does the plan require car/bike/home ownership?
      │
      ├── No ─────────────────────────────────────────► ELIGIBLE
      │
      └── Yes
           │
           ├── Ownership = true ──────────────────────► ELIGIBLE
           ├── Ownership = false ─────────────────────► INELIGIBLE
           └── Ownership = null ──────────────────────► NEEDS_INFORMATION
```

Decision priority:

```text
Any failed rule       → ineligible
No failure + missing  → needs_information
No failure or missing → eligible
```

`null` means unknown and is never treated as `false`.

## 3. ICP suitability score

```text
Explicit category interest ────────────── 30% ──┐
Budget alignment ──────────────────────── 20% ──┤
Requested-cover alignment ─────────────── 15% ──┤
Family/household need ─────────────────── 10% ──┼──► ICP score 0–1
Renewal timing ────────────────────────── 10% ──┤
Existing relationship ────────────────── 15% ──┘
```

```text
ICP = Σ(component score × configured weight) / Σ(configured weights)
```

### Component rules

```text
INTEREST
Category selected     → 1.00
Not selected          → 0.00

BUDGET
Budget missing        → 0.50
Premium ≤ budget      → 1.00
Premium > budget      → max(0, 1 - (premium-budget)/budget)

COVER
Requested cover known → min(plan, request) / max(plan, request)
Requested cover absent→ 0.50

FAMILY NEED
Family plan + requested family cover → 1.00
Family plan + dependants             → 0.80
Family plan + no demonstrated need   → 0.40
Non-family/asset plan                → 0.60

RENEWAL
Same-category renewal ≤30 days → 1.00
Same-category renewal ≤60 days → 0.70
Same-category renewal >60 days → 0.30
Renewal date unknown            → 0.50
No same-category policy         → 0.00

RELATIONSHIP
Existing customer + same category → 0.90
Existing customer, other category → 0.50
Not an existing customer          → 0.10
```

### Fit label

```text
ICP ≥ 0.70       → High
0.40 ≤ ICP < .70 → Medium
ICP < 0.40       → Low
```

Fit does not override eligibility.

## 4. Heuristic scoring mode

```text
Preference alignment ──┐
                       ├──► Alignment = 60% preference + 40% affordability
Affordability ──────────┘

ICP score ─────────────────────────── 50% ──┐
Alignment score ───────────────────── 30% ──┼──► Heuristic score
Company priority ──────────────────── 20% ──┘
```

```text
heuristic_score =
    0.50 × ICP
  + 0.30 × alignment
  + 0.20 × company_priority
```

In heuristic mode:

```text
final_rank_score   = heuristic_score
category_propensity = null
plan_propensity     = null
```

## 5. Synthetic ML training architecture

```text
Fixed seed 42 + product catalogue
                 │
                 ▼
Generate 500 synthetic customers
                 │
          ┌──────┴──────┐
          ▼             ▼
  Category examples   Presented-plan examples
  5 per customer      4–8 per customer
          │             │
          ▼             ▼
  Task A target       Task B target
  Buy category       Buy presented plan
  within 90 days?    within 90 days?
          │             │
          └──────┬──────┘
                 ▼
     Group split by customer ID
       80% training / 20% test
       No customer leakage
                 │
                 ▼
        Median-value imputation
                 │
       ┌─────────┼──────────┐
       ▼         ▼          ▼
   Logistic   Random     Decision Tree
  Regression  Forest       CART
              100 trees   max depth 6
              depth 8
```

The models are trained separately for category and plan tasks.

## 6. Model feature flow

```text
Customer + Category
       │
       ▼
Category features
├── interest flag
├── normalised age
├── normalised budget
├── dependants and family-cover flag
├── existing-customer flag
├── renewal flag and urgency
├── income-band ordinal
├── employment-type encoding
├── city tier
└── relevant asset status
       │
       ▼
Category model
       │
       ▼
Category propensity 0–1
```

```text
Customer + Plan
       │
       ├── All category features
       ├── Cover ratio
       ├── Premium-to-budget ratio
       ├── Company priority
       ├── Plan tier
       └── Normalised premium
       │
       ▼
Plan model
       │
       ▼
Plan propensity 0–1
```

The outputs are uncalibrated synthetic demo scores, not validated purchase probabilities.

## 7. ML inference flow

```text
Selected model
     │
     ├── logistic_regression
     ├── random_forest
     └── decision_tree
     │
     ▼
Is selected pipeline available?
     │ Yes                         │ No
     ▼                             ▼
Predict probability       Try Random Forest fallback
     │                             │
     │                    No model available
     │                             ▼
     │                           0.50
     ▼
Clamp result to 0–1 and round to four decimals
```

## 8. Final ML ranking

```text
ICP score ──────────────────────── 35% ──┐
Category propensity ────────────── 25% ──┤
Plan propensity ────────────────── 30% ──┼──► Final rank score 0–1
Company priority ───────────────── 10% ──┘
```

```text
final_rank_score =
    0.35 × ICP
  + 0.25 × category_propensity
  + 0.30 × plan_propensity
  + 0.10 × company_priority
```

Configured weights are divided by their total, so they are normalised during calculation.

## 9. Final action gate and sorting

```text
All plan scores calculated
           │
           ▼
Sort by eligibility group first
           │
    ┌──────┼──────────────┐
    ▼      ▼              ▼
Eligible  Needs info    Ineligible
group 1   group 2       group 3
    │      │              │
    ▼      ▼              ▼
Sort each group by final score descending
           │
           ▼
Top recommendations = first 3 eligible plans only
```

An ineligible plan cannot become actionable even when its numerical score is high.

## 10. Category scoring

```text
Category explicitly requested? ──Yes──► Category ICP = 0.80
              │ No
              ▼
       Category ICP = 0.20

Explicitly lacks required asset ──────► ICP = 0.00, ineligible
Required asset ownership unknown ─────► needs_information
```

With ML enabled, category propensity is predicted independently. Category scores are not forced to sum to one and plan scores are not silently averaged into category scores.

## 11. Existing-plan handling

```text
Customer already holds exact plan ID?
             │
       ┌─────┴─────┐
       ▼           ▼
      Yes          No
       │           │
       ▼           ▼
Add renewal /    Continue
duplicate notice normally
```

The current implementation flags the exact plan but does not numerically reduce its score.

## 12. Contact and handoff flow

Contact routing is separate from scoring.

```text
Customer opted out?
       │
  ┌────┴────┐
  ▼         ▼
 Yes        No
  │         │
  ▼         ▼
No contact  Preferred channel permitted and available?
                 │
            ┌────┴────┐
            ▼         ▼
           Yes        No
            │         │
            ▼         ▼
       Use preferred  Email fallback
                      → WhatsApp fallback
                      → Phone fallback
                      → No permitted channel
```

```text
Open sales case?
      │
 ┌────┴────┐
 ▼         ▼
Yes        No
 │         │
 ▼         ▼
Human      Standard workflow
handoff to
assigned agent
```

## 13. Explanation and output flow

```text
Eligibility + ICP + score components + customer evidence
                         │
                         ▼
              Deterministic explanation
                         │
                         ▼
Complete customer analysis
├── customer profile
├── metadata and settings snapshot
├── data quality
├── five category results
├── fifteen plan results
├── top three eligible recommendations
├── contact recommendation
├── handoff decision
└── summary
                         │
                         ▼
         backend/outputs/analysis_results.json
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
      API/UI tables   Charts         JSON downloads
```

## 14. Meaning of each output

```text
Eligibility          = May this plan be acted on?
ICP                   = How suitable is the plan?
Fit label             = Human-readable ICP band
Completeness          = Is enough information available?
Category propensity   = Synthetic category purchase signal
Plan propensity       = Synthetic presented-plan signal
Heuristic score       = Transparent non-ML ranking
Final rank score      = Ordering of opportunities
Contact route         = Permitted outreach channel
Human handoff         = Existing-case ownership decision
```

The core rule is:

```text
Eligibility controls action.
ICP measures suitability.
ML estimates synthetic purchase propensity.
Final ranking orders eligible opportunities.
Contact permissions control outreach.
```

