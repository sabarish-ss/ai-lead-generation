"""
backend/src/leadmatch/routes/products.py :: Product catalogue and product-centric prospect matching endpoints.
"""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, HTTPException, Request
from leadmatch.schemas import Plan, CustomerAnalysis

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=list[Plan])
def list_products(request: Request) -> list[Plan]:
    """Retrieve full product catalogue of 15 insurance plans across 5 categories."""
    return request.app.state.products


@router.get("/{plan_id}", response_model=Plan)
def get_product(plan_id: str, request: Request) -> Plan:
    """Retrieve single plan specification."""
    products: list[Plan] = request.app.state.products
    plan = next((p for p in products if p.plan_id == plan_id), None)
    if not plan:
        raise HTTPException(status_code=404, detail=f"Plan '{plan_id}' not found.")
    return plan


@router.get("/{plan_id}/matches", response_model=list[dict[str, Any]])
def get_product_matches(plan_id: str, request: Request) -> list[dict[str, Any]]:
    """Rank customers for a specific plan with suitability explanations."""
    products: list[Plan] = request.app.state.products
    plan = next((p for p in products if p.plan_id == plan_id), None)
    if not plan:
        raise HTTPException(status_code=404, detail=f"Plan '{plan_id}' not found.")

    analyses: list[CustomerAnalysis] = request.app.state.analysis_results or []
    if not analyses:
        raise HTTPException(status_code=400, detail="Analysis results not generated yet. Run /api/analyze first.")

    matches: list[dict[str, Any]] = []
    for a in analyses:
        p_res = next((p for p in a.plan_results if p.plan_id == plan_id), None)
        if not p_res:
            continue

        matches.append({
            "customer_id": a.customer_id,
            "customer_name": a.customer_profile.get("name", a.customer_id),
            "city": a.customer_profile.get("personal", {}).get("city"),
            "eligibility": p_res.eligibility,
            "icp_score": p_res.icp_score,
            "fit_label": p_res.fit_label,
            "propensity_score": p_res.plan_propensity,
            "final_rank_score": p_res.final_rank_score,
            "recommended_channel": a.contact_recommendation.recommended_channel or "Suppressed/None",
            "human_handoff": a.human_handoff.get("human_handoff", False),
            "explanation": p_res.explanation,
        })

    # Sort eligible first, then by final_rank_score descending
    def match_sort(m: dict[str, Any]) -> tuple[int, float]:
        status_rank = 0 if m["eligibility"] == "eligible" else (1 if m["eligibility"] == "needs_information" else 2)
        return (status_rank, -m["final_rank_score"])

    matches.sort(key=match_sort)
    return matches

