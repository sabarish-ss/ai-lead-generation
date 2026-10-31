"""
backend/src/leadmatch/ranking.py :: Heuristic scoring and final ranking engine for plans and categories.

ICP Fit + Propensity Scores + Company Priorities ──► Multi-Factor Ranking
"""

from __future__ import annotations

from leadmatch.schemas import (
    Customer,
    Plan,
    Settings,
    RankingWeights,
    PlanResult,
    CategoryResult,
)
from leadmatch.icp import (
    evaluate_eligibility,
    calculate_icp_score,
    get_fit_label,
    calculate_data_completeness,
)
from leadmatch.features import build_category_features, build_plan_features
from leadmatch.models import ModelManager


def calculate_heuristic_score(
    customer: Customer,
    plan: Plan,
    icp_score: float,
    settings: Settings,
) -> float:
    """Calculate transparent heuristic score without machine learning models."""
    # Stated category preference alignment
    pref_alignment = 1.0 if plan.category in customer.interest.categories else 0.2

    # Budget affordability alignment
    budget = customer.declared_financial.annual_insurance_budget
    if budget is not None and budget > 0:
        if plan.illustrative_annual_premium <= budget:
            affordability = 1.0
        else:
            affordability = max(0.1, 1.0 - (plan.illustrative_annual_premium - budget) / budget)
    else:
        affordability = 0.5  # Neutral when budget is unknown

    alignment_score = 0.6 * pref_alignment + 0.4 * affordability

    # Transparent combination: 50% ICP fit, 30% preference alignment, 20% company strategic priority
    raw = 0.50 * icp_score + 0.30 * alignment_score + 0.20 * plan.company_priority
    return round(min(1.0, max(0.0, raw)), 4)


def calculate_final_rank_score(
    icp_score: float,
    category_propensity: float | None,
    plan_propensity: float | None,
    company_priority: float,
    weights: RankingWeights,
    heuristic_score: float,
) -> float:
    """Calculate the final composite rank score."""
    if category_propensity is not None and plan_propensity is not None:
        total_weight = (
            weights.icp_score
            + weights.category_propensity
            + weights.plan_propensity
            + weights.company_priority
        )
        if total_weight <= 0:
            total_weight = 1.0

        score = (
            weights.icp_score * icp_score
            + weights.category_propensity * category_propensity
            + weights.plan_propensity * plan_propensity
            + weights.company_priority * company_priority
        ) / total_weight
        return round(min(1.0, max(0.0, score)), 4)
    else:
        # Heuristic mode: use heuristic score directly
        return heuristic_score


def rank_plans_for_customer(
    customer: Customer,
    plans: list[Plan],
    model_name: str,
    settings: Settings,
    model_manager: ModelManager | None = None,
) -> list[PlanResult]:
    """Evaluate and rank all 15 plans for a given customer."""
    results: list[PlanResult] = []

    # Check existing policy duplicates
    existing_plan_ids = {p.plan_id for p in customer.insurance_history.existing_policies}

    for plan in plans:
        # 1. Eligibility & ICP
        elig = evaluate_eligibility(customer, plan)
        icp = calculate_icp_score(customer, plan, settings.icp_weights)
        fit_lbl = get_fit_label(icp, settings.fit_thresholds)
        heur_score = calculate_heuristic_score(customer, plan, icp, settings)

        # 2. Propensities (if ML model selected and manager available)
        cat_prop: float | None = None
        pln_prop: float | None = None
        if model_name != "heuristic" and model_manager is not None and model_manager.is_trained:
            cat_feats = build_category_features(customer, plan.category, settings)
            cat_prop = model_manager.predict_category_propensity(cat_feats, model_name)

            pln_feats = build_plan_features(customer, plan, settings)
            pln_prop = model_manager.predict_plan_propensity(pln_feats, model_name)

        # 3. Final score
        final_score = calculate_final_rank_score(
            icp_score=icp,
            category_propensity=cat_prop,
            plan_propensity=pln_prop,
            company_priority=plan.company_priority,
            weights=settings.ranking_weights,
            heuristic_score=heur_score,
        )

        # Penalize or flag duplicate existing plan
        matched = list(elig.matched_rules)
        failed = list(elig.failed_rules)
        missing = list(elig.missing_rules)
        if plan.plan_id in existing_plan_ids:
            matched.append("Notice: Customer currently holds this exact plan (renewal opportunity).")

        supporting = {
            "customer_age": customer.personal.age,
            "declared_budget": customer.declared_financial.annual_insurance_budget,
            "plan_premium": plan.illustrative_annual_premium,
            "sum_insured": plan.sum_insured,
            "requested_cover": customer.interest.requested_cover.get(plan.category),
        }

        components = {
            "icp_score": icp,
            "company_priority": plan.company_priority,
            "heuristic_score": heur_score,
        }
        if cat_prop is not None:
            components["category_propensity"] = cat_prop
        if pln_prop is not None:
            components["plan_propensity"] = pln_prop

        results.append(
            PlanResult(
                plan_id=plan.plan_id,
                plan_name=plan.plan_name,
                category=plan.category,
                eligibility=elig.status,
                icp_score=icp,
                fit_label=fit_lbl,
                category_propensity=cat_prop,
                plan_propensity=pln_prop,
                heuristic_score=heur_score,
                company_priority=plan.company_priority,
                final_rank_score=final_score,
                score_components=components,
                matched_rules=matched,
                failed_rules=failed,
                missing_rules=missing,
                supporting_fields=supporting,
                explanation="",  # Will be populated by explanations module
            )
        )

    # Sort: Eligible first, then descending by final_rank_score
    def sort_key(item: PlanResult) -> tuple[int, float]:
        status_rank = 0 if item.eligibility == "eligible" else (1 if item.eligibility == "needs_information" else 2)
        return (status_rank, -item.final_rank_score)

    results.sort(key=sort_key)
    return results


def rank_categories_for_customer(
    customer: Customer,
    categories: list[str],
    model_name: str,
    settings: Settings,
    model_manager: ModelManager | None = None,
) -> list[CategoryResult]:
    """Evaluate and rank top-level categories without aggregating incompatible plans."""
    cat_results: list[CategoryResult] = []

    for cat in categories:
        has_interest = cat in customer.interest.categories

        # Asset eligibility for category
        cat_elig = "eligible"
        if cat == "car" and customer.assets.owns_car is False:
            cat_elig = "ineligible"
        elif cat == "bike" and customer.assets.owns_bike is False:
            cat_elig = "ineligible"
        elif cat == "home" and customer.assets.owns_home is False:
            cat_elig = "ineligible"
        elif (cat == "car" and customer.assets.owns_car is None) or \
             (cat == "bike" and customer.assets.owns_bike is None) or \
             (cat == "home" and customer.assets.owns_home is None):
            cat_elig = "needs_information"

        # Direct category ICP score
        base_score = 0.8 if has_interest else 0.2
        if cat_elig == "ineligible":
            base_score = 0.0

        fit_lbl = get_fit_label(base_score, settings.fit_thresholds)

        cat_prop: float | None = None
        if model_name != "heuristic" and model_manager is not None and model_manager.is_trained:
            cat_feats = build_category_features(customer, cat, settings)
            cat_prop = model_manager.predict_category_propensity(cat_feats, model_name)

        heur_score = base_score

        cat_results.append(
            CategoryResult(
                category=cat,
                icp_score=base_score,
                fit_label=fit_lbl,
                eligibility=cat_elig,
                category_propensity=cat_prop,
                heuristic_score=heur_score,
                data_completeness=0.85,
                explanation=f"Category '{cat}' is {'stated interest' if has_interest else 'not explicitly requested'}.",
            )
        )

    cat_results.sort(key=lambda c: (0 if c.eligibility == "eligible" else 1, -(c.category_propensity or c.icp_score)))
    return cat_results

