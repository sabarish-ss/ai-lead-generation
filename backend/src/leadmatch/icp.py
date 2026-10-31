"""
backend/src/leadmatch/icp.py :: Ideal Customer Profile (ICP) eligibility and suitability evaluation.

Customer + Plan ──► Hard Rules (Eligibility) + Soft Rules (Fit Score) ──► EligibilityResult + ICP Score
"""

from __future__ import annotations

from leadmatch.schemas import Customer, Plan, ICPWeights, FitThresholds, EligibilityResult


def evaluate_eligibility(customer: Customer, plan: Plan) -> EligibilityResult:
    """Evaluate hard eligibility criteria for a customer against a plan."""
    matched_rules: list[str] = []
    failed_rules: list[str] = []
    missing_rules: list[str] = []

    # 1. Plan active status
    if not plan.active:
        failed_rules.append("Plan is currently inactive.")
    else:
        matched_rules.append("Plan is active.")

    # 2. Location support
    if "ALL" in plan.supported_cities:
        matched_rules.append("Location supported (National).")
    elif customer.personal.city and customer.personal.city in plan.supported_cities:
        matched_rules.append(f"City '{customer.personal.city}' is supported.")
    elif customer.personal.city is None:
        missing_rules.append("Customer city is unknown.")
    else:
        failed_rules.append(f"City '{customer.personal.city}' is not in supported locations.")

    # 3. Age criteria
    cust_age = customer.personal.age
    if cust_age is None:
        missing_rules.append("Customer age is unknown.")
    elif cust_age < plan.minimum_age or cust_age > plan.maximum_age:
        failed_rules.append(f"Customer age {cust_age} outside allowable range ({plan.minimum_age}-{plan.maximum_age}).")
    else:
        matched_rules.append(f"Customer age {cust_age} meets requirement ({plan.minimum_age}-{plan.maximum_age}).")

    # 4. Asset requirements (distinguishing False vs None)
    if plan.required_asset == "car":
        if customer.assets.owns_car is True:
            matched_rules.append("Customer owns required asset: Car.")
        elif customer.assets.owns_car is False:
            failed_rules.append("Customer explicitly does not own a car.")
        else:
            missing_rules.append("Customer car ownership status is unknown.")

    elif plan.required_asset == "bike":
        if customer.assets.owns_bike is True:
            matched_rules.append("Customer owns required asset: Bike.")
        elif customer.assets.owns_bike is False:
            failed_rules.append("Customer explicitly does not own a bike.")
        else:
            missing_rules.append("Customer bike ownership status is unknown.")

    elif plan.required_asset == "home":
        if customer.assets.owns_home is True:
            matched_rules.append("Customer owns required asset: Home/Property.")
        elif customer.assets.owns_home is False:
            failed_rules.append("Customer explicitly does not own a home/property.")
        else:
            missing_rules.append("Customer home ownership status is unknown.")

    # Determine status
    if failed_rules:
        status = "ineligible"
    elif missing_rules:
        status = "needs_information"
    else:
        status = "eligible"

    return EligibilityResult(
        status=status,
        matched_rules=matched_rules,
        failed_rules=failed_rules,
        missing_rules=missing_rules,
    )


def calculate_icp_score(customer: Customer, plan: Plan, weights: ICPWeights) -> float:
    """Calculate weighted soft-fit ICP score (0.0 to 1.0)."""
    # 1. Stated interest match
    if plan.category in customer.interest.categories:
        interest_score = 1.0
    else:
        interest_score = 0.0

    # 2. Budget alignment (neutral 0.5 if budget unknown)
    budget = customer.declared_financial.annual_insurance_budget
    if budget is None or budget <= 0:
        budget_score = 0.5
    else:
        premium = plan.illustrative_annual_premium
        if premium <= budget:
            budget_score = 1.0
        else:
            ratio = (premium - budget) / budget
            budget_score = max(0.0, 1.0 - ratio)

    # 3. Requested cover match
    requested_cover = customer.interest.requested_cover.get(plan.category)
    if requested_cover is not None and requested_cover > 0:
        ratio = min(plan.sum_insured, requested_cover) / max(plan.sum_insured, requested_cover)
        cover_score = ratio
    else:
        cover_score = 0.5

    # 4. Family cover / household need
    if "family" in plan.product_type or plan.product_type == "family_floater":
        if customer.household.family_cover_requested:
            family_score = 1.0
        elif customer.household.dependants_count and customer.household.dependants_count > 0:
            family_score = 0.8
        else:
            family_score = 0.4
    else:
        # Individual or asset plan
        family_score = 0.6

    # 5. Renewal timing for existing policies
    renewal_score = 0.0
    for pol in customer.insurance_history.existing_policies:
        if pol.category == plan.category:
            if pol.renewal_due_days is not None:
                if pol.renewal_due_days <= 30:
                    renewal_score = 1.0
                elif pol.renewal_due_days <= 60:
                    renewal_score = 0.7
                else:
                    renewal_score = 0.3
            else:
                renewal_score = 0.5
            break

    # 6. Existing relationship
    if customer.insurance_history.existing_customer:
        has_same_category = any(p.category == plan.category for p in customer.insurance_history.existing_policies)
        rel_score = 0.9 if has_same_category else 0.5
    else:
        rel_score = 0.1

    # Weighted sum
    total_weight = (
        weights.interest_match
        + weights.budget_alignment
        + weights.cover_match
        + weights.family_need
        + weights.renewal_timing
        + weights.existing_relationship
    )
    if total_weight <= 0:
        total_weight = 1.0

    raw_score = (
        weights.interest_match * interest_score
        + weights.budget_alignment * budget_score
        + weights.cover_match * cover_score
        + weights.family_need * family_score
        + weights.renewal_timing * renewal_score
        + weights.existing_relationship * rel_score
    ) / total_weight

    return round(min(1.0, max(0.0, raw_score)), 4)


def get_fit_label(score: float, thresholds: FitThresholds) -> str:
    """Return High, Medium, or Low fit label based on score."""
    if score >= thresholds.high:
        return "High"
    if score >= thresholds.medium:
        return "Medium"
    return "Low"


def calculate_data_completeness(customer: Customer, plan: Plan) -> float:
    """Calculate the ratio of available relevant fields for this plan."""
    fields_to_check: list[Any] = [
        customer.personal.age,
        customer.personal.city,
        customer.personal.occupation,
        customer.personal.employment_type,
        customer.declared_financial.annual_income_band,
        customer.declared_financial.annual_insurance_budget,
        customer.household.dependants_count,
        customer.interest.categories,
        customer.contact.email_allowed,
    ]

    # Check relevant asset
    if plan.required_asset == "car":
        fields_to_check.append(customer.assets.owns_car)
    elif plan.required_asset == "bike":
        fields_to_check.append(customer.assets.owns_bike)
    elif plan.required_asset == "home":
        fields_to_check.append(customer.assets.owns_home)

    filled = sum(1 for val in fields_to_check if val is not None and val != [])
    return round(filled / len(fields_to_check), 2)

