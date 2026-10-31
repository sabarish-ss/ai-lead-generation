"""
backend/src/leadmatch/routes/analysis_routes.py :: Analysis trigger and results retrieval endpoints.
"""

from __future__ import annotations

from typing import Literal
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from leadmatch.schemas import CustomerAnalysis
from leadmatch.analysis import analyze_all_customers
from leadmatch.config import settings as app_cfg

router = APIRouter(prefix="/analysis", tags=["Analysis"])


class AnalyzeRequest(BaseModel):
    model_name: Literal["heuristic", "logistic_regression", "random_forest", "decision_tree"] = Field(
        default="random_forest",
        description="Scoring model to use for the analysis",
    )


@router.post("", response_model=list[CustomerAnalysis])
def run_analysis(request: Request, body: AnalyzeRequest | None = None) -> list[CustomerAnalysis]:
    """Execute customer scoring and plan ranking pipeline for all customers."""
    model_name = body.model_name if body else request.app.state.settings.default_model

    customers = request.app.state.customers
    products = request.app.state.products
    settings_obj = request.app.state.settings
    model_mgr = getattr(request.app.state, "model_manager", None)

    results = analyze_all_customers(
        customers=customers,
        products=products,
        settings=settings_obj,
        outputs_dir=app_cfg.outputs_dir,
        model_name=model_name,
        model_manager=model_mgr,
    )
    request.app.state.analysis_results = results
    return results


@router.get("/results", response_model=list[CustomerAnalysis])
def get_analysis_results(request: Request) -> list[CustomerAnalysis]:
    """Retrieve full analysis result objects for all customers."""
    results: list[CustomerAnalysis] | None = request.app.state.analysis_results
    if not results:
        raise HTTPException(status_code=404, detail="Analysis results not yet generated. Trigger POST /api/analysis first.")
    return results


@router.get("/results/{customer_id}", response_model=CustomerAnalysis)
def get_customer_analysis(customer_id: str, request: Request) -> CustomerAnalysis:
    """Retrieve full analysis object for a single customer."""
    results: list[CustomerAnalysis] | None = request.app.state.analysis_results
    if not results:
        raise HTTPException(status_code=404, detail="Analysis results not yet generated.")

    cust_analysis = next((r for r in results if r.customer_id == customer_id), None)
    if not cust_analysis:
        raise HTTPException(status_code=404, detail=f"No analysis found for customer '{customer_id}'.")
    return cust_analysis

