"""
backend/src/leadmatch/routes/overview.py :: Executive overview, portfolio KPIs, and lead priorities table.
"""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Request
from leadmatch.schemas import OverviewStats, HeatmapCell, PriorityOpportunity, CustomerAnalysis

router = APIRouter(prefix="/overview", tags=["Overview"])


@router.get("/stats", response_model=OverviewStats)
def get_overview_stats(request: Request) -> OverviewStats:
    """Compute high-level company overview summary KPIs."""
    customers = request.app.state.customers
    products = request.app.state.products
    analyses: list[CustomerAnalysis] = request.app.state.analysis_results or []

    categories = {p.category for p in products}

    high_fit_count = 0
    needs_info_count = 0
    no_channel_count = 0

    for a in analyses:
        has_high = any(p.fit_label == "High" and p.eligibility == "eligible" for p in a.plan_results)
        if has_high:
            high_fit_count += 1

        has_missing = any(p.eligibility == "needs_information" for p in a.plan_results)
        if has_missing or a.data_quality.missing_fields:
            needs_info_count += 1

        if not a.contact_recommendation.recommended_channel or a.customer_profile.get("contact", {}).get("opted_out", False):
            no_channel_count += 1

    return OverviewStats(
        customer_count=len(customers),
        category_count=len(categories),
        plan_count=len(products),
        high_fit_count=high_fit_count,
        needs_info_count=needs_info_count,
        no_channel_count=no_channel_count,
    )


@router.get("/heatmap", response_model=list[HeatmapCell])
def get_overview_heatmap(request: Request) -> list[HeatmapCell]:
    """Return customer-by-category suitability and propensity matrix."""
    analyses: list[CustomerAnalysis] = request.app.state.analysis_results or []
    matrix: list[HeatmapCell] = []

    for a in analyses:
        cust_name = a.customer_profile.get("name", a.customer_id)
        for cat_res in a.category_results:
            matrix.append(
                HeatmapCell(
                    customer_id=a.customer_id,
                    customer_name=cust_name,
                    category=cat_res.category,
                    icp_score=cat_res.icp_score,
                    fit_label=cat_res.fit_label,
                    eligibility=cat_res.eligibility,
                    propensity=cat_res.category_propensity,
                )
            )
    return matrix


@router.get("/priorities", response_model=list[PriorityOpportunity])
def get_prioritised_opportunities(request: Request) -> list[PriorityOpportunity]:
    """Generate company-wide actionable customer-plan opportunity pipeline."""
    analyses: list[CustomerAnalysis] = request.app.state.analysis_results or []
    priorities: list[PriorityOpportunity] = []

    for a in analyses:
        cust_name = a.customer_profile.get("name", a.customer_id)
        channel = a.contact_recommendation.recommended_channel or "No Channel (Suppressed)"

        for plan_res in a.plan_results:
            # Exclude opted-out customers from actionable prioritised list
            if a.customer_profile.get("contact", {}).get("opted_out", False):
                continue

            priorities.append(
                PriorityOpportunity(
                    customer_id=a.customer_id,
                    customer_name=cust_name,
                    category=plan_res.category,
                    plan_id=plan_res.plan_id,
                    plan_name=plan_res.plan_name,
                    eligibility=plan_res.eligibility,
                    icp_score=plan_res.icp_score,
                    propensity_score=plan_res.plan_propensity,
                    final_rank_score=plan_res.final_rank_score,
                    contact_route=channel,
                    main_reason=plan_res.explanation[:120] + "..." if len(plan_res.explanation) > 120 else plan_res.explanation,
                )
            )

    # Sort descending by final rank score
    def sort_priorities(item: PriorityOpportunity) -> tuple[int, float]:
        status_order = 0 if item.eligibility == "eligible" else (1 if item.eligibility == "needs_information" else 2)
        return (status_order, -item.final_rank_score)

    priorities.sort(key=sort_priorities)
    return priorities

