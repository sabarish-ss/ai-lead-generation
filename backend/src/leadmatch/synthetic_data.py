"""
backend/src/leadmatch/synthetic_data.py :: Synthetic dataset generation for Category & Plan ML propensity models.

Seed + Product Catalogue ──► 500 Synthetic Customers & Labeled Interactions ──► JSON Training Set
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

from leadmatch.schemas import (
    Customer,
    CustomerPersonal,
    DeclaredFinancial,
    Household,
    Assets,
    InsuranceHistory,
    InsurancePolicy,
    CustomerInterest,
    ContactPreferences,
    Plan,
)
from leadmatch.features import (
    build_category_features,
    build_plan_features,
    INCOME_BAND_MAP,
    METRO_CITIES,
)

CITIES_POOL = ["Bengaluru", "Delhi", "Mumbai", "Chennai", "Hyderabad", "Kolkata", "Pune", "Ahmedabad", "Jaipur", "Lucknow"]
OCCUPATIONS_POOL = ["Software Engineer", "Marketing Lead", "Sales Manager", "Doctor", "Teacher", "Consultant", "Accountant", "Architect"]
CATEGORIES = ["health", "term_life", "car", "bike", "home"]


def generate_synthetic_dataset(seed: int = 42, size: int = 500, products: list[Plan] | None = None) -> dict:
    """Generate 500 reproducible synthetic customer records with category and plan exposure targets."""
    rng = np.random.default_rng(seed)

    if products is None:
        raise ValueError("Products list is required to generate synthetic data.")

    category_examples: list[dict] = []
    plan_examples: list[dict] = []

    income_bands = list(INCOME_BAND_MAP.keys())

    for idx in range(1, size + 1):
        cust_id = f"SYNTH_{idx:04d}"
        age = int(rng.integers(19, 68))
        city = str(rng.choice(CITIES_POOL))
        occ = str(rng.choice(OCCUPATIONS_POOL))
        emp_type = str(rng.choice(["salaried", "business", "freelance"], p=[0.7, 0.2, 0.1]))

        # Income band
        inc_band = str(rng.choice(income_bands))
        # Derive budget roughly from income (approx 2% to 5% of monthly/annual income)
        inc_num = INCOME_BAND_MAP[inc_band]
        approx_income = inc_num * 300000
        budget = int(approx_income * rng.uniform(0.015, 0.045)) if rng.uniform() > 0.08 else None

        deps = int(rng.integers(0, 4))
        fam_cover = bool(deps > 0 and rng.uniform() > 0.3)

        # Asset ownership
        owns_car = bool(rng.uniform() > 0.5) if rng.uniform() > 0.08 else None
        owns_bike = bool(rng.uniform() > 0.4) if rng.uniform() > 0.08 else None
        owns_home = bool(rng.uniform() > 0.6) if rng.uniform() > 0.10 else None

        # Existing policy
        is_existing = bool(rng.uniform() > 0.7)
        existing_pols: list[InsurancePolicy] = []
        if is_existing:
            ex_cat = str(rng.choice(CATEGORIES))
            renewal_days = int(rng.integers(5, 120))
            existing_pols.append(
                InsurancePolicy(
                    category=ex_cat,
                    provider="Our Demo Insurer",
                    plan_id=f"{ex_cat.upper()}_PREV",
                    renewal_due_days=renewal_days,
                )
            )

        # Stated interests (1 to 3 categories)
        n_interests = int(rng.integers(1, 4))
        interests = list(rng.choice(CATEGORIES, size=n_interests, replace=False))

        req_cover: dict[str, int] = {}
        if "health" in interests:
            req_cover["health"] = int(rng.choice([500000, 1000000, 2000000]))
        if "term_life" in interests:
            req_cover["term_life"] = int(rng.choice([5000000, 10000000, 20000000]))
        if "home" in interests:
            req_cover["home"] = int(rng.choice([2500000, 5000000, 10000000]))

        customer = Customer(
            customer_id=cust_id,
            name=f"Synth User {idx}",
            email=f"synth_{idx}@example.test",
            phone=None,
            profile_source="mock_synthetic_training",
            personal=CustomerPersonal(age=age, city=city, occupation=occ, employment_type=emp_type),
            declared_financial=DeclaredFinancial(annual_income_band=inc_band, annual_insurance_budget=budget),
            household=Household(dependants_count=deps, family_cover_requested=fam_cover),
            assets=Assets(owns_car=owns_car, owns_bike=owns_bike, owns_home=owns_home),
            insurance_history=InsuranceHistory(
                existing_customer=is_existing,
                existing_policies=existing_pols,
                competitor_policies=[],
                open_sales_case=False,
                assigned_agent=None,
            ),
            interest=CustomerInterest(categories=interests, requested_cover=req_cover),
            contact=ContactPreferences(preferred_channel="email", email_allowed=True, whatsapp_allowed=False, phone_allowed=False, opted_out=False),
            missing_fields=[],
        )

        # 1. Generate Task A: Category Examples (5 per customer)
        for cat in CATEGORIES:
            cat_features = build_category_features(customer, cat)

            # Noisy logistic outcome for purchase within 90 days
            # Positive drivers: stated interest (+2.2), renewal timing (+1.8), budget (+0.8), deps for health/life (+0.6)
            latent = -1.8  # base intercept
            if cat_features["has_interest"] > 0:
                latent += 2.4
            if cat_features["has_renewal_in_category"] > 0:
                latent += 1.8 * cat_features["renewal_urgency"]
            if cat_features["budget_normalized"] > 0:
                latent += 0.8 * min(1.0, cat_features["budget_normalized"])
            if cat in ("health", "term_life") and cat_features["dependants_count"] > 0:
                latent += 0.7

            # Add zero-mean Gaussian noise (sigma=0.35)
            latent += rng.normal(0, 0.35)
            prob = 1.0 / (1.0 + np.exp(-latent))
            purchased = int(prob >= 0.5)

            category_examples.append({
                "customer_id": cust_id,
                "category": cat,
                "features": cat_features,
                "purchased": purchased,
            })

        # 2. Generate Task B: Plan Exposure Examples (sampled 4-8 plans)
        n_sample = int(rng.integers(4, 9))
        sampled_plans = list(rng.choice(products, size=n_sample, replace=False))

        for plan in sampled_plans:
            plan_features = build_plan_features(customer, plan)

            # Plan purchase given exposure
            # Base latent: conditional on category interest
            is_interested = plan.category in interests
            latent_plan = -1.5 if is_interested else -3.2

            # Cover alignment (+1.2), budget ratio (+1.0), company priority (+0.5)
            if plan_features["cover_ratio"] >= 0.8 and plan_features["cover_ratio"] <= 1.5:
                latent_plan += 1.3
            if plan_features["premium_to_budget_ratio"] > 0 and plan_features["premium_to_budget_ratio"] <= 1.0:
                latent_plan += 1.1
            latent_plan += 0.5 * plan.company_priority
            latent_plan += rng.normal(0, 0.35)

            prob_plan = 1.0 / (1.0 + np.exp(-latent_plan))
            purchased_plan = int(prob_plan >= 0.5)

            plan_examples.append({
                "customer_id": cust_id,
                "plan_id": plan.plan_id,
                "category": plan.category,
                "features": plan_features,
                "purchased": purchased_plan,
            })

    dataset = {
        "metadata": {
            "seed": seed,
            "n_customers": size,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "category_examples_count": len(category_examples),
            "plan_examples_count": len(plan_examples),
        },
        "category_examples": category_examples,
        "plan_examples": plan_examples,
    }
    return dataset


def save_synthetic_data(data: dict, data_dir: Path) -> Path:
    """Save synthetic training data to data/synthetic_training_data.json."""
    data_dir.mkdir(parents=True, exist_ok=True)
    out_path = data_dir / "synthetic_training_data.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return out_path


def load_synthetic_data(data_dir: Path) -> dict:
    """Load synthetic training data from disk."""
    in_path = data_dir / "synthetic_training_data.json"
    if not in_path.exists():
        raise FileNotFoundError(f"Synthetic training data missing at {in_path}")
    with open(in_path, "r", encoding="utf-8") as f:
        return json.load(f)

