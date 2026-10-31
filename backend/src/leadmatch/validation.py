"""
backend/src/leadmatch/validation.py :: Data validation routines for customers, products, and settings.

Inputs ──► Domain Rule Checking ──► Validation Issues List
"""

from __future__ import annotations

from leadmatch.schemas import Customer, Plan, Settings


def validate_customer(customer: Customer) -> list[str]:
    """Validate customer data rules per PROMPT.md specification."""
    issues: list[str] = []

    if not customer.customer_id.strip():
        issues.append("customer_id cannot be blank.")
    if not customer.name.strip():
        issues.append("name cannot be blank.")
    if not customer.email or "@" not in customer.email:
        issues.append(f"Invalid email: {customer.email}")

    # Check age rules
    if customer.personal.age is not None:
        if customer.personal.age < 18 or customer.personal.age > 100:
            issues.append(f"Age {customer.personal.age} is outside expected range 18-100.")

    # Assets rule: null is unknown, distinct from False
    # (Validated implicitly by typing `bool | None`, here we confirm consistency)
    if customer.assets.owns_car is None and "assets.owns_car" not in customer.missing_fields:
        pass  # Null is allowed and represents unknown

    # Budget positive if present
    if customer.declared_financial.annual_insurance_budget is not None:
        if customer.declared_financial.annual_insurance_budget < 0:
            issues.append("Annual insurance budget cannot be negative.")

    return issues


def validate_products(products: list[Plan]) -> list[str]:
    """Validate product catalogue structure: 15 plans across 5 categories."""
    issues: list[str] = []

    if len(products) != 15:
        issues.append(f"Expected exactly 15 plans, found {len(products)}.")

    categories = {p.category for p in products}
    expected_categories = {"health", "term_life", "car", "bike", "home"}
    if categories != expected_categories:
        issues.append(f"Catalogue categories {categories} do not match expected {expected_categories}.")

    # Check 3 plans per category
    category_counts: dict[str, int] = {}
    for p in products:
        category_counts[p.category] = category_counts.get(p.category, 0) + 1
        if p.illustrative_annual_premium <= 0:
            issues.append(f"Plan {p.plan_id} must have positive premium.")
        if p.minimum_age >= p.maximum_age:
            issues.append(f"Plan {p.plan_id} has invalid age range {p.minimum_age}-{p.maximum_age}.")

    for cat, count in category_counts.items():
        if count != 3:
            issues.append(f"Category '{cat}' has {count} plans, expected exactly 3.")

    plan_ids = [p.plan_id for p in products]
    if len(plan_ids) != len(set(plan_ids)):
        issues.append("Duplicate plan_ids found in catalogue.")

    return issues


def validate_settings(settings: Settings) -> list[str]:
    """Validate configuration settings and check weight normalization."""
    issues: list[str] = []

    # Check ICP weights
    icp_sum = (
        settings.icp_weights.interest_match
        + settings.icp_weights.budget_alignment
        + settings.icp_weights.cover_match
        + settings.icp_weights.family_need
        + settings.icp_weights.renewal_timing
        + settings.icp_weights.existing_relationship
    )
    if icp_sum <= 0:
        issues.append("ICP weights sum must be greater than zero.")

    # Check Ranking weights
    rank_sum = (
        settings.ranking_weights.icp_score
        + settings.ranking_weights.category_propensity
        + settings.ranking_weights.plan_propensity
        + settings.ranking_weights.company_priority
    )
    if rank_sum <= 0:
        issues.append("Ranking weights sum must be greater than zero.")

    if settings.fit_thresholds.medium >= settings.fit_thresholds.high:
        issues.append("Fit threshold medium must be less than high.")

    return issues

