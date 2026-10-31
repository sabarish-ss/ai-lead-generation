"""
backend/src/leadmatch/routes/models_routes.py :: ML model metrics, confusion matrices, and feature importances.
"""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, HTTPException, Request
from leadmatch.schemas import ModelMetrics

router = APIRouter(prefix="/models", tags=["Models"])


@router.get("/metrics", response_model=dict[str, Any])
def get_all_model_metrics(request: Request) -> dict[str, Any]:
    """Return comparative metrics across Logistic Regression, Random Forest, and Decision Tree."""
    mgr = getattr(request.app.state, "model_manager", None)
    if not mgr or not mgr.is_trained:
        raise HTTPException(status_code=400, detail="Models have not been trained yet.")

    return {
        "category_task": {name: m.model_dump() for name, m in mgr.category_metrics.items()},
        "plan_task": {name: m.model_dump() for name, m in mgr.plan_metrics.items()},
        "feature_importance_rf_category": mgr.get_feature_importance("random_forest", "category"),
        "feature_importance_rf_plan": mgr.get_feature_importance("random_forest", "plan"),
        "synthetic_data_note": "Models are trained on synthetic simulated customer interaction data. Propensity scores are demo estimations, not calibrated real-world probabilities.",
    }


@router.get("/feature-importance/{model_name}", response_model=dict[str, float])
def get_feature_importance_by_model(model_name: str, request: Request, task: str = "category") -> dict[str, float]:
    """Retrieve ordered feature importances for a specific trained model."""
    mgr = getattr(request.app.state, "model_manager", None)
    if not mgr or not mgr.is_trained:
        raise HTTPException(status_code=400, detail="Models have not been trained yet.")

    return mgr.get_feature_importance(model_name, task=task)

