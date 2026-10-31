"""
backend/src/leadmatch/routes/customers.py :: Customer listing and detail endpoints.
"""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, HTTPException, Request
from leadmatch.schemas import Customer

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.get("", response_model=list[dict[str, Any]])
def list_customers(request: Request) -> list[dict[str, Any]]:
    """Return summary list of all seeded demo customers."""
    customers: list[Customer] = request.app.state.customers
    analyses = request.app.state.analysis_results or []
    analyses_by_id = {a.customer_id: a for a in analyses}

    summaries: list[dict[str, Any]] = []
    for c in customers:
        analysis = analyses_by_id.get(c.customer_id)
        top_fit = analysis.top_recommendations[0].fit_label if (analysis and analysis.top_recommendations) else "Pending"
        top_plan = analysis.top_recommendations[0].plan_name if (analysis and analysis.top_recommendations) else "None"
        route = analysis.contact_recommendation.recommended_channel if analysis else "email"

        summaries.append({
            "customer_id": c.customer_id,
            "name": c.name,
            "email": c.email,
            "city": c.personal.city,
            "occupation": c.personal.occupation,
            "income_band": c.declared_financial.annual_income_band,
            "budget": c.declared_financial.annual_insurance_budget,
            "interests": c.interest.categories,
            "top_fit": top_fit,
            "top_recommended_plan": top_plan,
            "recommended_channel": route,
            "opted_out": c.contact.opted_out,
            "has_open_case": c.insurance_history.open_sales_case,
        })
    return summaries


@router.get("/{customer_id}", response_model=Customer)
def get_customer(customer_id: str, request: Request) -> Customer:
    """Retrieve full customer profile JSON."""
    customers: list[Customer] = request.app.state.customers
    cust = next((c for c in customers if c.customer_id == customer_id), None)
    if not cust:
        raise HTTPException(status_code=404, detail=f"Customer '{customer_id}' not found.")
    return cust

