"""
backend/src/leadmatch/models.py :: ML models (Logistic Regression, Random Forest, Decision Tree CART) for category and plan propensity.

Synthetic Training Data ──► GroupSplit (No Leak) ──► Imputation Pipeline ──► Trained Models & Metrics
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    brier_score_loss,
    confusion_matrix,
)

from leadmatch.schemas import ModelMetrics
from leadmatch.features import get_feature_names


class ModelManager:
    """Manages trained ML pipelines, in-memory caching, evaluation metrics, and inference."""

    def __init__(self) -> None:
        self.category_models: dict[str, Pipeline] = {}
        self.plan_models: dict[str, Pipeline] = {}
        self.category_metrics: dict[str, ModelMetrics] = {}
        self.plan_metrics: dict[str, ModelMetrics] = {}
        self.category_feature_names: list[str] = get_feature_names("category")
        self.plan_feature_names: list[str] = get_feature_names("plan")
        self.is_trained: bool = False

    def predict_category_propensity(self, features: dict[str, float], model_name: str) -> float | None:
        """Predict demo purchase propensity for a customer-category interaction."""
        if model_name == "heuristic":
            return None  # Heuristic mode leaves ML propensity null

        pipeline = self.category_models.get(model_name)
        if pipeline is None:
            # Fallback to random forest or first available
            pipeline = self.category_models.get("random_forest")
        if pipeline is None:
            return 0.5

        df_row = pd.DataFrame([[features.get(f, -1.0) for f in self.category_feature_names]], columns=self.category_feature_names)
        try:
            proba = float(pipeline.predict_proba(df_row)[0][1])
            return round(min(1.0, max(0.0, proba)), 4)
        except Exception:
            return 0.5

    def predict_plan_propensity(self, features: dict[str, float], model_name: str) -> float | None:
        """Predict demo purchase propensity for a customer-plan exposure."""
        if model_name == "heuristic":
            return None

        pipeline = self.plan_models.get(model_name)
        if pipeline is None:
            pipeline = self.plan_models.get("random_forest")
        if pipeline is None:
            return 0.5

        df_row = pd.DataFrame([[features.get(f, -1.0) for f in self.plan_feature_names]], columns=self.plan_feature_names)
        try:
            proba = float(pipeline.predict_proba(df_row)[0][1])
            return round(min(1.0, max(0.0, proba)), 4)
        except Exception:
            return 0.5

    def get_feature_importance(self, model_name: str, task: str = "category") -> dict[str, float]:
        """Extract global feature importances or normalized coefficients."""
        models_dict = self.category_models if task == "category" else self.plan_models
        feature_names = self.category_feature_names if task == "category" else self.plan_feature_names

        pipeline = models_dict.get(model_name)
        if pipeline is None:
            return {}

        clf = pipeline.named_steps.get("clf")
        if clf is None:
            return {}

        importances: dict[str, float] = {}
        if hasattr(clf, "feature_importances_"):
            raw_vals = clf.feature_importances_
            for name, val in zip(feature_names, raw_vals):
                importances[name] = round(float(val), 4)
        elif hasattr(clf, "coef_"):
            # Logistic Regression absolute coefficients normalized
            abs_coefs = np.abs(clf.coef_[0])
            total = np.sum(abs_coefs) if np.sum(abs_coefs) > 0 else 1.0
            norm_coefs = abs_coefs / total
            for name, val in zip(feature_names, norm_coefs):
                importances[name] = round(float(val), 4)

        # Sort descending
        return dict(sorted(importances.items(), key=lambda item: item[1], reverse=True))

    def save_metrics(self, outputs_dir: Path) -> Path:
        """Persist model evaluation metrics to outputs/model_metrics.json."""
        outputs_dir.mkdir(parents=True, exist_ok=True)
        metrics_file = outputs_dir / "model_metrics.json"

        all_metrics = {
            "category_task": {name: m.model_dump() for name, m in self.category_metrics.items()},
            "plan_task": {name: m.model_dump() for name, m in self.plan_metrics.items()},
            "feature_importance_rf_category": self.get_feature_importance("random_forest", "category"),
            "feature_importance_rf_plan": self.get_feature_importance("random_forest", "plan"),
        }

        with open(metrics_file, "w", encoding="utf-8") as f:
            json.dump(all_metrics, f, indent=2)
        return metrics_file


def _build_pipeline(model_type: str, feature_names: list[str], seed: int) -> Pipeline:
    """Construct an sklearn Pipeline with imputation and classifier."""
    preprocessor = ColumnTransformer(
        transformers=[("num", SimpleImputer(strategy="median"), feature_names)],
        remainder="drop",
    )

    if model_type == "logistic_regression":
        clf = LogisticRegression(max_iter=1000, random_state=seed)
    elif model_type == "random_forest":
        clf = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=seed)
    elif model_type == "decision_tree":
        # Note: DecisionTreeClassifier in scikit-learn is an optimized CART implementation (not J48)
        clf = DecisionTreeClassifier(max_depth=6, random_state=seed)
    else:
        raise ValueError(f"Unknown model_type: {model_type}")

    return Pipeline([("preprocess", preprocessor), ("clf", clf)])


def _evaluate_pipeline(
    pipeline: Pipeline,
    x_test: pd.DataFrame,
    y_test: np.ndarray,
    model_name: str,
    task: str,
) -> ModelMetrics:
    """Calculate ROC-AUC, Precision, Recall, F1, Brier Score, and Confusion Matrix."""
    y_pred = pipeline.predict(x_test)
    y_proba = pipeline.predict_proba(x_test)[:, 1]

    # Metrics with zero-division handling
    try:
        auc = float(roc_auc_score(y_test, y_proba))
    except Exception:
        auc = None

    try:
        prec = float(precision_score(y_test, y_pred, zero_division=0))
    except Exception:
        prec = None

    try:
        rec = float(recall_score(y_test, y_pred, zero_division=0))
    except Exception:
        rec = None

    try:
        f1 = float(f1_score(y_test, y_pred, zero_division=0))
    except Exception:
        f1 = None

    try:
        brier = float(brier_score_loss(y_test, y_proba))
    except Exception:
        brier = None

    try:
        cm = confusion_matrix(y_test, y_pred).tolist()
    except Exception:
        cm = [[0, 0], [0, 0]]

    return ModelMetrics(
        model_name=model_name,
        task=task,
        roc_auc=round(auc, 4) if auc is not None else None,
        precision=round(prec, 4) if prec is not None else None,
        recall=round(rec, 4) if rec is not None else None,
        f1=round(f1, 4) if f1 is not None else None,
        brier_score=round(brier, 4) if brier is not None else None,
        confusion_matrix=cm,
    )


def train_all_models(training_data: dict, seed: int = 42) -> ModelManager:
    """Train Logistic Regression, Random Forest, and CART Decision Tree pipelines without train/test leak."""
    manager = ModelManager()

    # 1. Prepare Category Task (Task A)
    cat_records = training_data["category_examples"]
    cat_df = pd.DataFrame([r["features"] for r in cat_records])
    cat_y = np.array([r["purchased"] for r in cat_records])
    cat_groups = [r["customer_id"] for r in cat_records]

    # Group split by customer_id
    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
    train_idx, test_idx = next(gss.split(cat_df, cat_y, groups=cat_groups))

    x_cat_train, x_cat_test = cat_df.iloc[train_idx], cat_df.iloc[test_idx]
    y_cat_train, y_cat_test = cat_y[train_idx], cat_y[test_idx]

    for model_name in ["logistic_regression", "random_forest", "decision_tree"]:
        pipe = _build_pipeline(model_name, manager.category_feature_names, seed)
        pipe.fit(x_cat_train, y_cat_train)
        manager.category_models[model_name] = pipe
        metrics = _evaluate_pipeline(pipe, x_cat_test, y_cat_test, model_name, "category")
        manager.category_metrics[model_name] = metrics

    # 2. Prepare Plan Task (Task B)
    plan_records = training_data["plan_examples"]
    plan_df = pd.DataFrame([r["features"] for r in plan_records])
    plan_y = np.array([r["purchased"] for r in plan_records])
    plan_groups = [r["customer_id"] for r in plan_records]

    gss_plan = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
    train_p_idx, test_p_idx = next(gss_plan.split(plan_df, plan_y, groups=plan_groups))

    x_plan_train, x_plan_test = plan_df.iloc[train_p_idx], plan_df.iloc[test_p_idx]
    y_plan_train, y_plan_test = plan_y[train_p_idx], plan_y[test_p_idx]

    for model_name in ["logistic_regression", "random_forest", "decision_tree"]:
        pipe = _build_pipeline(model_name, manager.plan_feature_names, seed)
        pipe.fit(x_plan_train, y_plan_train)
        manager.plan_models[model_name] = pipe
        metrics = _evaluate_pipeline(pipe, x_plan_test, y_plan_test, model_name, "plan")
        manager.plan_metrics[model_name] = metrics

    manager.is_trained = True
    return manager

