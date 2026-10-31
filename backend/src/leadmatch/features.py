"""
backend/src/leadmatch/features.py :: Feature engineering for category and plan propensity models.

Customer + Product Details ──► Feature Extraction & Imputation ──► Numeric Vectors
"""

from __future__ import annotations

from typing import Literal
from leadmatch.schemas import Customer, Plan, Settings

INCOME_BAND_MAP: dict[str, float] = {
    "3L-5L": 1.0,
    "5L-10L": 2.0,
    "8L-12L": 3.0,
    "10L-15L": 4.0,
    "12L-15L": 4.5,
    "15L-20L": 5.0,
    "20L-30L": 6.0,
    "25L-35L": 7.0,
}

EMPLOYMENT_TYPE_MAP: dict[str, float] = {
    "salaried": 1.0,
    "business": 0.8,
    "freelance": 0.5,
}

METRO_CITIES: set[str] = {
    "Bengaluru", "Delhi", "Mumbai", "Chennai", "Hyderabad", "Kolkata", "Pune"
}


def build_category_features(
    customer: Customer,
    category: str,
    settings: Settings | None = None,
) -> dict[str, float]:
    """Construct customer-category interaction features for Task A."""
    # Stated interest flag
    has_interest = 1.0 if category in customer.interest.categories else 0.0

    # Age normalized between 18 and 75
    if customer.personal.age is not None:
        age_norm = max(0.0, min(1.0, (customer.personal.age - 18) / 57.0))
    else:
        age_norm = 0.5

    # Budget normalized or sentinel
    budget = customer.declared_financial.annual_insurance_budget
    budget_val = float(budget) / 50000.0 if budget is not None and budget > 0 else -1.0

    # Household
    deps = customer.household.dependants_count
    has_deps = 1.0 if deps is not None and deps > 0 else (0.0 if deps == 0 else -1.0)
    deps_count = float(deps) if deps is not None else 0.0
    family_cover = 1.0 if customer.household.family_cover_requested is True else 0.0

    # History
    existing_cust = 1.0 if customer.insurance_history.existing_customer else 0.0
    has_renewal = 0.0
    renewal_urgency = 0.0
    for pol in customer.insurance_history.existing_policies:
        if pol.category == category:
            has_renewal = 1.0
            if pol.renewal_due_days is not None:
                renewal_urgency = max(0.0, min(1.0, (90.0 - pol.renewal_due_days) / 90.0))
            break

    # Socio-economic indicators
    income_val = INCOME_BAND_MAP.get(customer.declared_financial.annual_income_band or "", -1.0)
    emp_val = EMPLOYMENT_TYPE_MAP.get((customer.personal.employment_type or "").lower(), -1.0)

    city_val = 0.5
    if customer.personal.city:
        city_val = 1.0 if customer.personal.city in METRO_CITIES else 0.4

    # Asset flags (1.0 = owns, 0.0 = doesn't own, -1.0 = unknown)
    if category == "car":
        asset_val = 1.0 if customer.assets.owns_car is True else (0.0 if customer.assets.owns_car is False else -1.0)
    elif category == "bike":
        asset_val = 1.0 if customer.assets.owns_bike is True else (0.0 if customer.assets.owns_bike is False else -1.0)
    elif category == "home":
        asset_val = 1.0 if customer.assets.owns_home is True else (0.0 if customer.assets.owns_home is False else -1.0)
    else:
        asset_val = 1.0  # not asset dependent

    return {
        "has_interest": has_interest,
        "age_normalized": round(age_norm, 4),
        "budget_normalized": round(budget_val, 4),
        "has_dependants": has_deps,
        "dependants_count": deps_count,
        "family_cover_flag": family_cover,
        "is_existing_customer": existing_cust,
        "has_renewal_in_category": has_renewal,
        "renewal_urgency": round(renewal_urgency, 4),
        "income_band_ordinal": income_val,
        "employment_type_encoded": emp_val,
        "city_tier": city_val,
        "relevant_asset_status": asset_val,
    }


def build_plan_features(
    customer: Customer,
    plan: Plan,
    settings: Settings | None = None,
) -> dict[str, float]:
    """Construct customer-plan exposure features for Task B."""
    cat_feats = build_category_features(customer, plan.category, settings)

    # Cover ratio
    requested_cover = customer.interest.requested_cover.get(plan.category)
    if requested_cover is not None and requested_cover > 0:
        cover_ratio = round(min(2.0, plan.sum_insured / requested_cover), 4)
    else:
        cover_ratio = 1.0

    # Premium to budget ratio
    budget = customer.declared_financial.annual_insurance_budget
    if budget is not None and budget > 0:
        premium_ratio = round(min(3.0, plan.illustrative_annual_premium / budget), 4)
    else:
        premium_ratio = -1.0

    # Plan tier ordinal
    if "TP" in plan.plan_id or "5L" in plan.plan_id or "25L" in plan.plan_id or "50L" in plan.plan_id:
        tier = 1.0
    elif "COMP" in plan.plan_id or "10L" in plan.plan_id or "1CR" in plan.plan_id:
        tier = 2.0
    else:
        tier = 3.0

    plan_specific = {
        "cover_ratio": cover_ratio,
        "premium_to_budget_ratio": premium_ratio,
        "company_priority": plan.company_priority,
        "plan_tier_ordinal": tier,
        "plan_premium_normalized": round(plan.illustrative_annual_premium / 40000.0, 4),
    }

    return {**cat_feats, **plan_specific}


def get_feature_names(task: Literal["category", "plan"]) -> list[str]:
    """Return exact ordered list of feature keys for model consistency."""
    base_names = [
        "has_interest",
        "age_normalized",
        "budget_normalized",
        "has_dependants",
        "dependants_count",
        "family_cover_flag",
        "is_existing_customer",
        "has_renewal_in_category",
        "renewal_urgency",
        "income_band_ordinal",
        "employment_type_encoded",
        "city_tier",
        "relevant_asset_status",
    ]
    if task == "category":
        return base_names
    return base_names + [
        "cover_ratio",
        "premium_to_budget_ratio",
        "company_priority",
        "plan_tier_ordinal",
        "plan_premium_normalized",
    ]

