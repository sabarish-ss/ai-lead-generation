"""
backend/src/leadmatch/analysis.py :: Full customer analysis orchestrator producing complete JSON payloads.

Customer Records + Catalogue + Settings + ML ──► CustomerAnalysis ──► outputs/analysis_results.json
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from leadmatch.schemas import (
    Customer,
    Plan,
    Settings,
    CustomerAnalysis,
    DataQuality,
    AnalysisMetadata,
)
from leadmatch.ranking import rank_plans_for_customer, rank_categories_for_customer
from leadmatch.explanations import generate_plan_explanation, generate_summary
from leadmatch.contact import recommend_contact, determine_handoff
from leadmatch.data_loader import save_analysis_results
from leadmatch.models import ModelManager

ALL_CATEGORIES = ["health", "term_life", "car", "bike", "home"]


def analyze_customer(
    customer: Customer,
    products: list[Plan],
    settings: Settings,
    model_name: str = "random_forest",
    model_manager: ModelManager | None = None,
) -> CustomerAnalysis:
    """Perform end-to-end ICP, propensity, ranking, explanation, and contact routing for one customer."""
    # 1. Rank plans
    plan_results = rank_plans_for_customer(
        customer=customer,
        plans=products,
        model_name=model_name,
        settings=settings,
        model_manager=model_manager,
    )

    # 2. Attach explanations to each plan
    for pr in plan_results:
        matching_plan = next((p for p in products if p.plan_id == pr.plan_id), None)
        if matching_plan:
            pr.explanation = generate_plan_explanation(customer, matching_plan, pr)

    # 3. Top recommendations (top 3 eligible only)
    top_eligible = [p for p in plan_results if p.eligibility == "eligible"][:3]

    # 4. Rank categories
    category_results = rank_categories_for_customer(
        customer=customer,
        categories=ALL_CATEGORIES,
        model_name=model_name,
        settings=settings,
        model_manager=model_manager,
    )

    # 5. Contact recommendation and human handoff
    contact_rec = recommend_contact(customer)
    handoff_dict = determine_handoff(customer)

    # 6. Data quality metrics
    missing: list[str] = list(customer.missing_fields)
    if customer.declared_financial.annual_insurance_budget is None and "declared_financial.annual_insurance_budget" not in missing:
        missing.append("declared_financial.annual_insurance_budget")
    if customer.declared_financial.annual_income_band is None and "declared_financial.annual_income_band" not in missing:
        missing.append("declared_financial.annual_income_band")

    # Completeness fraction
    total_key_fields = 10
    completeness = round(max(0.1, 1.0 - (len(missing) / total_key_fields)), 2)

    data_quality = DataQuality(
        completeness=completeness,
        missing_fields=missing,
        conflicting_fields=[],
    )

    # 7. Metadata
    meta = AnalysisMetadata(
        generated_at=datetime.now(timezone.utc).isoformat(),
        model=model_name,
        random_seed=settings.random_seed,
        synthetic_demo=True,
        settings_snapshot=settings.model_dump(),
    )

    summary_text = generate_summary(customer, top_eligible)

    return CustomerAnalysis(
        customer_id=customer.customer_id,
        customer_profile=customer.model_dump(),
        analysis_metadata=meta,
        data_quality=data_quality,
        category_results=category_results,
        plan_results=plan_results,
        top_recommendations=top_eligible,
        contact_recommendation=contact_rec,
        human_handoff=handoff_dict,
        summary=summary_text,
    )


def analyze_all_customers(
    customers: list[Customer],
    products: list[Plan],
    settings: Settings,
    outputs_dir: Path,
    model_name: str = "random_forest",
    model_manager: ModelManager | None = None,
) -> list[CustomerAnalysis]:
    """Analyze all customers, rank opportunities, and persist output JSON."""
    analyses: list[CustomerAnalysis] = []
    for cust in customers:
        res = analyze_customer(
            customer=cust,
            products=products,
            settings=settings,
            model_name=model_name,
            model_manager=model_manager,
        )
        analyses.append(res)

    save_analysis_results(analyses, outputs_dir)
    return analyses

