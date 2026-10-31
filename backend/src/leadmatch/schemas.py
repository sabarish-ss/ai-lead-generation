"""
backend/src/leadmatch/schemas.py :: Canonical Pydantic schemas for data validation and API contracts.

Raw JSON / HTTP ──► Pydantic Validation & Normalization ──► Typed Domain Models
"""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field, model_validator


# =============================================================================
# CUSTOMER DOMAIN SCHEMAS
# =============================================================================

class CustomerPersonal(BaseModel):
    age: int | None = Field(default=None, description="Age in years")
    city: str | None = Field(default=None, description="City of residence")
    occupation: str | None = Field(default=None, description="Primary occupation")
    employment_type: str | None = Field(default=None, description="salaried, business, freelance")


class DeclaredFinancial(BaseModel):
    annual_income_band: str | None = Field(default=None, description="e.g. 10L-15L")
    annual_insurance_budget: int | None = Field(default=None, description="Annual budget in INR")
    source: str | None = Field(default="mock_customer_disclosure")


class Household(BaseModel):
    dependants_count: int | None = Field(default=None, description="Number of dependants")
    family_cover_requested: bool | None = Field(default=None, description="True if family floater wanted")


class Assets(BaseModel):
    owns_car: bool | None = Field(default=None, description="True/False, or None if unknown")
    owns_bike: bool | None = Field(default=None, description="True/False, or None if unknown")
    owns_home: bool | None = Field(default=None, description="True/False, or None if unknown")


class InsurancePolicy(BaseModel):
    category: str = Field(description="health, term_life, car, bike, home")
    provider: str = Field(description="Policy issuer name")
    plan_id: str = Field(description="Unique plan identifier")
    renewal_due_days: int | None = Field(default=None, description="Days until renewal")


class InsuranceHistory(BaseModel):
    existing_customer: bool = Field(default=False)
    existing_policies: list[InsurancePolicy] = Field(default_factory=list)
    competitor_policies: list[InsurancePolicy] = Field(default_factory=list)
    open_sales_case: bool = Field(default=False)
    assigned_agent: str | None = Field(default=None)


class CustomerInterest(BaseModel):
    categories: list[str] = Field(default_factory=list, description="Requested categories")
    requested_cover: dict[str, int] = Field(default_factory=dict, description="Requested sum insured by category")
    enquiry: str | None = Field(default=None)


class ContactPreferences(BaseModel):
    preferred_channel: str | None = Field(default="email")
    email_allowed: bool = Field(default=True)
    whatsapp_allowed: bool = Field(default=False)
    phone_allowed: bool = Field(default=False)
    opted_out: bool = Field(default=False)


class Customer(BaseModel):
    customer_id: str = Field(description="Unique customer ID, e.g. C001")
    name: str = Field(description="Customer full name")
    email: str = Field(description="Customer email address")
    phone: str | None = Field(default=None)
    profile_source: str = Field(default="mock_enriched_profile")
    personal: CustomerPersonal = Field(default_factory=CustomerPersonal)
    declared_financial: DeclaredFinancial = Field(default_factory=DeclaredFinancial)
    household: Household = Field(default_factory=Household)
    assets: Assets = Field(default_factory=Assets)
    insurance_history: InsuranceHistory = Field(default_factory=InsuranceHistory)
    interest: CustomerInterest = Field(default_factory=CustomerInterest)
    contact: ContactPreferences = Field(default_factory=ContactPreferences)
    missing_fields: list[str] = Field(default_factory=list)

    @model_validator(mode="before")
    @classmethod
    def normalize_input(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        # Convert any sub-model instances to dicts
        for key in ["personal", "declared_financial", "household", "assets", "insurance_history", "interest", "contact"]:
            val = data.get(key)
            if isinstance(val, BaseModel):
                data[key] = val.model_dump()

        # Check if incoming dict is flat or nested
        personal = data.get("personal") or {
            "age": data.get("age"),
            "city": data.get("city"),
            "occupation": data.get("occupation"),
            "employment_type": data.get("employment_type"),
        }

        # Financial budget
        budget_val = data.get("annual_insurance_budget") or data.get("monthly_insurance_budget")
        income_val = data.get("annual_income_band") or data.get("annual_income_range")
        financial = data.get("declared_financial") or {
            "annual_income_band": income_val,
            "annual_insurance_budget": budget_val,
            "source": data.get("financial_source", "mock_customer_disclosure"),
        }

        # Household
        deps = data.get("dependants_count") if data.get("dependants_count") is not None else data.get("dependants")
        household = data.get("household") or {
            "dependants_count": deps,
            "family_cover_requested": data.get("family_cover_requested"),
        }

        # Assets
        assets = data.get("assets") or {
            "owns_car": data.get("owns_car"),
            "owns_bike": data.get("owns_bike"),
            "owns_home": data.get("owns_home"),
        }

        # Insurance history
        history = data.get("insurance_history") or {
            "existing_customer": data.get("existing_customer", False),
            "existing_policies": data.get("existing_policies", []),
            "competitor_policies": data.get("competitor_policies", []),
            "open_sales_case": data.get("open_sales_case", False),
            "assigned_agent": data.get("assigned_agent"),
        }
        # If car renewal is specified directly
        if data.get("car_renewal_in_days") is not None and not history.get("existing_policies"):
            history["existing_customer"] = True
            history["existing_policies"] = [
                {
                    "category": "car",
                    "provider": "Our Demo Insurer",
                    "plan_id": "CAR_BASIC",
                    "renewal_due_days": data.get("car_renewal_in_days"),
                }
            ]

        # Interests
        cats = data.get("interests") or data.get("categories") or []
        req_cov = data.get("requested_cover") or {}
        if isinstance(data.get("interest"), dict):
            interest = data["interest"]
        else:
            interest = {
                "categories": cats,
                "requested_cover": req_cov,
                "enquiry": data.get("enquiry"),
            }

        # Contact permissions
        perms = data.get("contact_permissions") or {}
        contact = data.get("contact") or {
            "preferred_channel": data.get("preferred_contact") or data.get("preferred_channel", "email"),
            "email_allowed": perms.get("email", data.get("email_allowed", True)),
            "whatsapp_allowed": perms.get("whatsapp", data.get("whatsapp_allowed", False)),
            "phone_allowed": perms.get("phone", data.get("phone_allowed", False)),
            "opted_out": data.get("opted_out", False),
        }

        # Missing fields detection
        missing = list(data.get("missing_fields", []))
        if assets.get("owns_car") is None and "assets.owns_car" not in missing:
            missing.append("assets.owns_car")
        if assets.get("owns_bike") is None and "assets.owns_bike" not in missing:
            missing.append("assets.owns_bike")
        if assets.get("owns_home") is None and "assets.owns_home" not in missing:
            missing.append("assets.owns_home")
        if financial.get("annual_insurance_budget") is None and "declared_financial.annual_insurance_budget" not in missing:
            missing.append("declared_financial.annual_insurance_budget")

        return {
            "customer_id": data.get("customer_id", "C000"),
            "name": data.get("name", "Unknown Customer"),
            "email": data.get("email", "unknown@example.test"),
            "phone": data.get("phone"),
            "profile_source": data.get("profile_source", "mock_enriched_profile"),
            "personal": personal,
            "declared_financial": financial,
            "household": household,
            "assets": assets,
            "insurance_history": history,
            "interest": interest,
            "contact": contact,
            "missing_fields": missing,
        }


# =============================================================================
# PRODUCT CATALOGUE SCHEMAS
# =============================================================================

class Plan(BaseModel):
    plan_id: str = Field(description="Unique plan ID, e.g. HEALTH_10L")
    category: str = Field(description="health, term_life, car, bike, home")
    product_type: str = Field(description="family_floater, term_life, comprehensive, etc.")
    plan_name: str = Field(description="Human readable plan name")
    sum_insured: int = Field(default=0, description="Sum insured in INR")
    illustrative_annual_premium: int = Field(default=0, description="Annual illustrative premium in INR")
    description: str = Field(default="", description="Plan description")
    features: list[str] = Field(default_factory=list)
    supported_cities: list[str] = Field(default_factory=lambda: ["ALL"])
    minimum_age: int = Field(default=18)
    maximum_age: int = Field(default=65)
    required_asset: str | None = Field(default=None, description="car, bike, home, or None")
    active: bool = Field(default=True)
    company_priority: float = Field(default=0.5, ge=0.0, le=1.0)

    @model_validator(mode="before")
    @classmethod
    def normalize_plan(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        # Age normalization
        min_age = data.get("minimum_age") if data.get("minimum_age") is not None else data.get("min_age", 18)
        max_age = data.get("maximum_age") if data.get("maximum_age") is not None else data.get("max_age", 65)

        # Cities normalization
        cities = data.get("supported_cities")
        if not cities:
            raw_cities = data.get("eligible_cities", "ALL")
            cities = [raw_cities] if isinstance(raw_cities, str) else list(raw_cities)

        # Sum insured and premium normalization
        sum_ins = data.get("sum_insured")
        sum_ins_val = int(sum_ins) if sum_ins is not None else 0
        prem = data.get("illustrative_annual_premium")
        prem_val = int(prem) if prem is not None else 0

        # Description / Features
        feats = data.get("features", [])
        desc = data.get("description")
        if not desc:
            desc = f"{data.get('plan_name', 'Plan')} providing {'cover with ' + ', '.join(feats) if feats else 'standard coverage'}."

        return {
            "plan_id": data.get("plan_id", "PLAN"),
            "category": data.get("category", "health"),
            "product_type": data.get("product_type", "standard"),
            "plan_name": data.get("plan_name", "Plan"),
            "sum_insured": sum_ins_val,
            "illustrative_annual_premium": prem_val,
            "description": desc,
            "features": feats,
            "supported_cities": cities,
            "minimum_age": int(min_age),
            "maximum_age": int(max_age),
            "required_asset": data.get("required_asset"),
            "active": data.get("active", True),
            "company_priority": float(data.get("company_priority", 0.5)),
        }


# =============================================================================
# CONFIGURATION & SETTINGS SCHEMAS
# =============================================================================

class ICPWeights(BaseModel):
    interest_match: float = Field(default=0.30, ge=0.0)
    budget_alignment: float = Field(default=0.20, ge=0.0)
    cover_match: float = Field(default=0.15, ge=0.0)
    family_need: float = Field(default=0.10, ge=0.0)
    renewal_timing: float = Field(default=0.10, ge=0.0)
    existing_relationship: float = Field(default=0.15, ge=0.0)


class RankingWeights(BaseModel):
    icp_score: float = Field(default=0.35, ge=0.0)
    category_propensity: float = Field(default=0.25, ge=0.0)
    plan_propensity: float = Field(default=0.30, ge=0.0)
    company_priority: float = Field(default=0.10, ge=0.0)


class FitThresholds(BaseModel):
    high: float = Field(default=0.70, ge=0.0, le=1.0)
    medium: float = Field(default=0.40, ge=0.0, le=1.0)


class Settings(BaseModel):
    icp_weights: ICPWeights = Field(default_factory=ICPWeights)
    ranking_weights: RankingWeights = Field(default_factory=RankingWeights)
    fit_thresholds: FitThresholds = Field(default_factory=FitThresholds)
    high_priority_lead_threshold: float = Field(default=0.75)
    random_seed: int = Field(default=42)
    synthetic_training_size: int = Field(default=500)
    default_model: str = Field(default="random_forest")


# =============================================================================
# RESULTS & EXPLANATIONS SCHEMAS
# =============================================================================

class EligibilityResult(BaseModel):
    status: Literal["eligible", "ineligible", "needs_information"]
    matched_rules: list[str] = Field(default_factory=list)
    failed_rules: list[str] = Field(default_factory=list)
    missing_rules: list[str] = Field(default_factory=list)


class CategoryResult(BaseModel):
    category: str
    icp_score: float
    fit_label: str
    eligibility: str
    category_propensity: float | None = None
    heuristic_score: float
    data_completeness: float
    explanation: str


class PlanResult(BaseModel):
    plan_id: str
    plan_name: str
    category: str
    eligibility: str
    icp_score: float
    fit_label: str
    category_propensity: float | None = None
    plan_propensity: float | None = None
    heuristic_score: float
    company_priority: float
    final_rank_score: float
    score_components: dict[str, float] = Field(default_factory=dict)
    matched_rules: list[str] = Field(default_factory=list)
    failed_rules: list[str] = Field(default_factory=list)
    missing_rules: list[str] = Field(default_factory=list)
    supporting_fields: dict[str, Any] = Field(default_factory=dict)
    explanation: str


class ContactRecommendation(BaseModel):
    recommended_channel: str | None = None
    channel_reason: str = ""
    human_handoff: bool = False
    handoff_reason: str = ""


class DataQuality(BaseModel):
    completeness: float
    missing_fields: list[str] = Field(default_factory=list)
    conflicting_fields: list[str] = Field(default_factory=list)


class AnalysisMetadata(BaseModel):
    generated_at: str
    model: str
    random_seed: int = 42
    synthetic_demo: bool = True
    settings_snapshot: dict[str, Any] = Field(default_factory=dict)


class CustomerAnalysis(BaseModel):
    customer_id: str
    customer_profile: dict[str, Any]
    analysis_metadata: AnalysisMetadata
    data_quality: DataQuality
    category_results: list[CategoryResult] = Field(default_factory=list)
    plan_results: list[PlanResult] = Field(default_factory=list)
    top_recommendations: list[PlanResult] = Field(default_factory=list)
    contact_recommendation: ContactRecommendation = Field(default_factory=ContactRecommendation)
    human_handoff: dict[str, Any] = Field(default_factory=dict)
    summary: str = ""


class OverviewStats(BaseModel):
    customer_count: int
    category_count: int
    plan_count: int
    high_fit_count: int
    needs_info_count: int
    no_channel_count: int


class ModelMetrics(BaseModel):
    model_name: str
    task: str
    roc_auc: float | None = None
    precision: float | None = None
    recall: float | None = None
    f1: float | None = None
    brier_score: float | None = None
    confusion_matrix: list[list[int]] | None = None


class HeatmapCell(BaseModel):
    customer_id: str
    customer_name: str
    category: str
    icp_score: float
    fit_label: str
    eligibility: str
    propensity: float | None = None


class PriorityOpportunity(BaseModel):
    customer_id: str
    customer_name: str
    category: str
    plan_id: str
    plan_name: str
    eligibility: str
    icp_score: float
    propensity_score: float | None = None
    final_rank_score: float
    contact_route: str
    main_reason: str
