"""
backend/src/leadmatch/explanations.py :: Deterministic natural language explanations without LLM dependencies.

Rules + Scores + Supporting Fields ──► Explainable Human-Readable Rationales
"""

from __future__ import annotations

from leadmatch.schemas import Customer, Plan, PlanResult


def generate_plan_explanation(customer: Customer, plan: Plan, plan_result: PlanResult) -> str:
    """Generate deterministic, evidence-grounded explanation for why a plan received its score."""
    parts: list[str] = []

    # 1. Eligibility explanation
    if plan_result.eligibility == "ineligible":
        reasons = "; ".join(plan_result.failed_rules)
        return f"[Ineligible]: {reasons}. This plan cannot be recommended."
    elif plan_result.eligibility == "needs_information":
        missing = "; ".join(plan_result.missing_rules)
        return f"[Needs Information]: Key qualification criteria missing ({missing}). Contact customer to verify eligibility."

    # 2. Category relevance & intent
    if plan.category in customer.interest.categories:
        parts.append(f"{plan.category.capitalize()} insurance is highly relevant because {customer.name} explicitly expressed interest.")
    else:
        parts.append(f"{plan.category.capitalize()} was evaluated based on demographic profile and potential need.")

    # 3. Sum insured & cover match
    req_cover = customer.interest.requested_cover.get(plan.category)
    if req_cover:
        if plan.sum_insured == req_cover:
            parts.append(f"The ₹{plan.sum_insured:,} sum insured matches their exact requested coverage.")
        elif plan.sum_insured < req_cover:
            parts.append(f"Provides ₹{plan.sum_insured:,} cover as an accessible entry point toward their ₹{req_cover:,} goal.")
        else:
            parts.append(f"Offers enhanced ₹{plan.sum_insured:,} protection, exceeding their base request of ₹{req_cover:,}.")

    # 4. Budget & affordability
    budget = customer.declared_financial.annual_insurance_budget
    if budget is not None:
        if plan.illustrative_annual_premium <= budget:
            parts.append(f"The illustrative annual premium of ₹{plan.illustrative_annual_premium:,} is comfortably within their declared budget of ₹{budget:,}.")
        else:
            diff = plan.illustrative_annual_premium - budget
            parts.append(f"The premium of ₹{plan.illustrative_annual_premium:,} exceeds declared budget by ₹{diff:,}, which moderately lowers affordability.")
    else:
        parts.append(f"Annual premium is ₹{plan.illustrative_annual_premium:,} (customer has not disclosed an explicit budget).")

    # 5. Household / Family alignment
    if "family" in plan.product_type or plan.product_type == "family_floater":
        if customer.household.family_cover_requested:
            parts.append(f"Matches their explicit request for family floater coverage for {customer.household.dependants_count or 0} dependants.")
        elif customer.household.dependants_count and customer.household.dependants_count > 0:
            parts.append(f"Suitable for protecting their household of {customer.household.dependants_count} dependants.")

    # 6. Strategic priority & ML propensity note
    if plan.company_priority >= 0.8:
        parts.append(f"Includes positive weighting from company strategic priority ({plan.company_priority}).")

    if plan_result.plan_propensity is not None:
        parts.append(f"[Model Signal]: Demo purchase propensity score is {plan_result.plan_propensity:.2f}.")

    return " ".join(parts)


def generate_summary(customer: Customer, top_recommendations: list[PlanResult]) -> str:
    """Generate overall customer lead summary paragraph."""
    if customer.contact.opted_out:
        return f"{customer.name} has opted out of marketing communications. No outreach should be initiated."

    if not top_recommendations:
        return f"No eligible insurance plans could be recommended for {customer.name} based on current disclosures."

    top_names = [f"{r.plan_name} (Score: {r.final_rank_score:.2f})" for r in top_recommendations[:2]]
    return (
        f"Primary opportunities for {customer.name} ({customer.personal.city or 'Unknown city'}, {customer.personal.occupation or 'Customer'}): "
        f"{', '.join(top_names)}. Fit driven by declared interest and budget parameters."
    )

