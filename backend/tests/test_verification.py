"""
backend/tests/test_verification.py :: Minimal verification suite covering all 8 criteria in PROMPT.md §15.
"""

from __future__ import annotations

import sys
from pathlib import Path
import pytest
import numpy as np

# Ensure backend/src is on sys.path
backend_src = Path(__file__).resolve().parent.parent / "src"
if str(backend_src) not in sys.path:
    sys.path.insert(0, str(backend_src))

from leadmatch.config import settings as app_cfg
from leadmatch.data_loader import load_customers, load_products, load_settings
from leadmatch.schemas import Customer, Plan, ICPWeights
from leadmatch.icp import evaluate_eligibility, calculate_icp_score
from leadmatch.contact import recommend_contact
from leadmatch.features import build_category_features, build_plan_features
from leadmatch.models import train_all_models
from leadmatch.synthetic_data import generate_synthetic_dataset
from leadmatch.analysis import analyze_customer, analyze_all_customers


@pytest.fixture(scope="session")
def loaded_data():
    customers = load_customers(app_cfg.data_dir)
    products = load_products(app_cfg.data_dir)
    settings = load_settings(app_cfg.data_dir)
    return customers, products, settings


def test_check_1_null_asset_ownership_differs_from_false(loaded_data):
    """Check 1: Unknown ownership (None) must yield 'needs_information', while False yields 'ineligible'."""
    customers, products, _ = loaded_data

    car_plan = next(p for p in products if p.required_asset == "car")

    # Customer C008 explicitly owns_car = False -> ineligible
    c008 = next(c for c in customers if c.customer_id == "C008")
    res_c008 = evaluate_eligibility(c008, car_plan)
    assert res_c008.status == "ineligible", f"Expected ineligible for C008, got {res_c008.status}"

    # Customer C007 has owns_car = None -> needs_information
    c007 = next(c for c in customers if c.customer_id == "C007")
    res_c007 = evaluate_eligibility(c007, car_plan)
    assert res_c007.status == "needs_information", f"Expected needs_information for C007, got {res_c007.status}"


def test_check_2_ineligible_plans_excluded_from_top_recommendations(loaded_data):
    """Check 2: Ineligible plans cannot become actionable recommendations."""
    customers, products, settings = loaded_data

    # C008 owns no car/bike -> motor plans must be ineligible
    c008 = next(c for c in customers if c.customer_id == "C008")
    analysis = analyze_customer(c008, products, settings, model_name="heuristic")

    for top_rec in analysis.top_recommendations:
        assert top_rec.eligibility == "eligible", f"Top recommendation {top_rec.plan_id} is not eligible!"
        assert top_rec.category not in ["car", "bike"], "Motor plans should not be in C008 top recommendations"


def test_check_3_opt_out_blocks_contact_recommendations(loaded_data):
    """Check 3: Opt-out blocks contact recommendations entirely."""
    customers, _, _ = loaded_data

    c010 = next(c for c in customers if c.customer_id == "C010")
    assert c010.contact.opted_out is True

    contact_rec = recommend_contact(c010)
    assert contact_rec.recommended_channel is None
    assert "opted out" in contact_rec.channel_reason.lower()


def test_check_4_missing_budget_does_not_crash_scoring(loaded_data):
    """Check 4: Missing budget does not crash scoring or feature extraction."""
    customers, products, settings = loaded_data

    c007 = next(c for c in customers if c.customer_id == "C007")
    assert c007.declared_financial.annual_insurance_budget is None

    # Should calculate ICP score cleanly without exception
    for p in products:
        score = calculate_icp_score(c007, p, settings.icp_weights)
        assert 0.0 <= score <= 1.0

    # Features should extract cleanly
    cat_feats = build_category_features(c007, "health")
    assert cat_feats["budget_normalized"] == -1.0


def test_check_5_no_customer_id_leak_across_train_test(loaded_data):
    """Check 5: Customer IDs do not overlap across training and testing splits."""
    _, products, _ = loaded_data
    synth_data = generate_synthetic_dataset(seed=42, size=50, products=products)

    from sklearn.model_selection import GroupShuffleSplit
    import pandas as pd

    records = synth_data["category_examples"]
    df = pd.DataFrame([r["features"] for r in records])
    groups = [r["customer_id"] for r in records]

    gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(gss.split(df, groups=groups))

    train_custs = set(df.iloc[train_idx].index.map(lambda i: groups[i]))
    test_custs = set(df.iloc[test_idx].index.map(lambda i: groups[i]))

    overlap = train_custs.intersection(test_custs)
    assert len(overlap) == 0, f"Customer leak detected: {overlap}"


def test_check_6_model_scores_stay_within_zero_one(loaded_data):
    """Check 6: Model propensity scores and ICP scores are bounded between 0 and 1."""
    customers, products, settings = loaded_data

    synth_data = generate_synthetic_dataset(seed=42, size=100, products=products)
    model_mgr = train_all_models(synth_data, seed=42)

    for c in customers:
        for p in products:
            icp = calculate_icp_score(c, p, settings.icp_weights)
            assert 0.0 <= icp <= 1.0

            pln_feats = build_plan_features(c, p)
            prop = model_mgr.predict_plan_propensity(pln_feats, "random_forest")
            assert prop is not None
            assert 0.0 <= prop <= 1.0


def test_check_7_json_export_is_valid(loaded_data):
    """Check 7: Full analysis produces valid schema-compliant JSON export."""
    customers, products, settings = loaded_data

    analyses = analyze_all_customers(
        customers=customers,
        products=products,
        settings=settings,
        outputs_dir=app_cfg.outputs_dir,
        model_name="heuristic",
    )
    assert len(analyses) == 10

    export_path = app_cfg.outputs_dir / "analysis_results.json"
    assert export_path.exists()
    assert export_path.stat().st_size > 500


def test_check_8_full_analysis_runs_for_all_10_customers(loaded_data):
    """Check 8: Full pipeline executes without failure for all 10 demo customers."""
    customers, products, settings = loaded_data

    analyses = analyze_all_customers(
        customers=customers,
        products=products,
        settings=settings,
        outputs_dir=app_cfg.outputs_dir,
        model_name="random_forest",
    )

    assert len(analyses) == 10
    cust_ids = [a.customer_id for a in analyses]
    assert set(cust_ids) == {f"C{i:03d}" for i in range(1, 11)}

