"""
backend/src/leadmatch/routes/downloads.py :: File download endpoints for raw and derived JSON artifacts.
"""

from __future__ import annotations

import json
from fastapi import APIRouter, HTTPException, Request, Response
from leadmatch.config import settings as app_cfg
from leadmatch.schemas import CustomerAnalysis

router = APIRouter(prefix="/downloads", tags=["Downloads"])


@router.get("/customers")
def download_customers() -> Response:
    """Download customers.json file."""
    path = app_cfg.data_dir / "customers.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="customers.json missing.")
    content = path.read_text(encoding="utf-8")
    return Response(
        content=content,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="customers.json"'},
    )


@router.get("/products")
def download_products() -> Response:
    """Download products.json file."""
    path = app_cfg.data_dir / "products.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="products.json missing.")
    content = path.read_text(encoding="utf-8")
    return Response(
        content=content,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="products.json"'},
    )


@router.get("/settings")
def download_settings() -> Response:
    """Download settings.json file."""
    path = app_cfg.data_dir / "settings.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="settings.json missing.")
    content = path.read_text(encoding="utf-8")
    return Response(
        content=content,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="settings.json"'},
    )


@router.get("/analysis")
def download_analysis_results() -> Response:
    """Download analysis_results.json file."""
    path = app_cfg.outputs_dir / "analysis_results.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="analysis_results.json missing. Run analysis first.")
    content = path.read_text(encoding="utf-8")
    return Response(
        content=content,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="analysis_results.json"'},
    )


@router.get("/metrics")
def download_model_metrics() -> Response:
    """Download model_metrics.json file."""
    path = app_cfg.outputs_dir / "model_metrics.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="model_metrics.json missing.")
    content = path.read_text(encoding="utf-8")
    return Response(
        content=content,
        media_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="model_metrics.json"'},
    )


@router.get("/customer/{customer_id}")
def download_single_customer_analysis(customer_id: str, request: Request) -> Response:
    """Download complete analysis JSON for one customer."""
    analyses: list[CustomerAnalysis] = request.app.state.analysis_results or []
    item = next((a for a in analyses if a.customer_id == customer_id), None)
    if not item:
        raise HTTPException(status_code=404, detail=f"Analysis for customer {customer_id} not found.")

    content = json.dumps(item.model_dump(), indent=2)
    return Response(
        content=content,
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="analysis_{customer_id}.json"'},
    )

