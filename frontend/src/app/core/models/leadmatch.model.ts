/**
 * Core TypeScript models mirroring FastAPI backend schemas.
 */

export interface CustomerPersonal {
  age: number | null;
  city: string | null;
  occupation: string | null;
  employment_type: string | null;
}

export interface DeclaredFinancial {
  annual_income_band: string | null;
  annual_insurance_budget: number | null;
  source: string | null;
}

export interface Household {
  dependants_count: number | null;
  family_cover_requested: boolean | null;
}

export interface Assets {
  owns_car: boolean | null;
  owns_bike: boolean | null;
  owns_home: boolean | null;
}

export interface InsurancePolicy {
  category: string;
  provider: string;
  plan_id: string;
  renewal_due_days: number | null;
}

export interface InsuranceHistory {
  existing_customer: boolean;
  existing_policies: InsurancePolicy[];
  competitor_policies: InsurancePolicy[];
  open_sales_case: boolean;
  assigned_agent: string | null;
}

export interface CustomerInterest {
  categories: string[];
  requested_cover: Record<string, number>;
  enquiry: string | null;
}

export interface ContactPreferences {
  preferred_channel: string | null;
  email_allowed: boolean;
  whatsapp_allowed: boolean;
  phone_allowed: boolean;
  opted_out: boolean;
}

export interface Customer {
  customer_id: string;
  name: string;
  email: string;
  phone: string | null;
  profile_source: string;
  personal: CustomerPersonal;
  declared_financial: DeclaredFinancial;
  household: Household;
  assets: Assets;
  insurance_history: InsuranceHistory;
  interest: CustomerInterest;
  contact: ContactPreferences;
  missing_fields: string[];
}

export interface CustomerSummary {
  customer_id: string;
  name: string;
  email: string;
  city: string | null;
  occupation: string | null;
  income_band: string | null;
  budget: number | null;
  interests: string[];
  top_fit: string;
  top_recommended_plan: string;
  recommended_channel: string;
  opted_out: boolean;
  has_open_case: boolean;
}

export interface Plan {
  plan_id: string;
  category: string;
  product_type: string;
  plan_name: string;
  sum_insured: number;
  illustrative_annual_premium: number;
  description: string;
  features: string[];
  supported_cities: string[];
  minimum_age: number;
  maximum_age: number;
  required_asset: string | null;
  active: boolean;
  company_priority: number;
}

export interface ICPWeights {
  interest_match: number;
  budget_alignment: number;
  cover_match: number;
  family_need: number;
  renewal_timing: number;
  existing_relationship: number;
}

export interface RankingWeights {
  icp_score: number;
  category_propensity: number;
  plan_propensity: number;
  company_priority: number;
}

export interface FitThresholds {
  high: number;
  medium: number;
}

export interface Settings {
  icp_weights: ICPWeights;
  ranking_weights: RankingWeights;
  fit_thresholds: FitThresholds;
  high_priority_lead_threshold: number;
  random_seed: number;
  synthetic_training_size: number;
  default_model: string;
}

export interface CategoryResult {
  category: string;
  icp_score: number;
  fit_label: string;
  eligibility: string;
  category_propensity: number | null;
  heuristic_score: number;
  data_completeness: number;
  explanation: string;
}

export interface PlanResult {
  plan_id: string;
  plan_name: string;
  category: string;
  eligibility: 'eligible' | 'ineligible' | 'needs_information';
  icp_score: number;
  fit_label: string;
  category_propensity: number | null;
  plan_propensity: number | null;
  heuristic_score: number;
  company_priority: number;
  final_rank_score: number;
  score_components: Record<string, number>;
  matched_rules: string[];
  failed_rules: string[];
  missing_rules: string[];
  supporting_fields: Record<string, any>;
  explanation: string;
}

export interface ContactRecommendation {
  recommended_channel: string | null;
  channel_reason: string;
  human_handoff: boolean;
  handoff_reason: string;
}

export interface DataQuality {
  completeness: number;
  missing_fields: string[];
  conflicting_fields: string[];
}

export interface AnalysisMetadata {
  generated_at: string;
  model: string;
  random_seed: number;
  synthetic_demo: boolean;
  settings_snapshot: Record<string, any>;
}

export interface CustomerAnalysis {
  customer_id: string;
  customer_profile: Record<string, any>;
  analysis_metadata: AnalysisMetadata;
  data_quality: DataQuality;
  category_results: CategoryResult[];
  plan_results: PlanResult[];
  top_recommendations: PlanResult[];
  contact_recommendation: ContactRecommendation;
  human_handoff: Record<string, any>;
  summary: string;
}

export interface OverviewStats {
  customer_count: number;
  category_count: number;
  plan_count: number;
  high_fit_count: number;
  needs_info_count: number;
  no_channel_count: number;
}

export interface HeatmapCell {
  customer_id: string;
  customer_name: string;
  category: string;
  icp_score: number;
  fit_label: string;
  eligibility: string;
  propensity: number | null;
}

export interface PriorityOpportunity {
  customer_id: string;
  customer_name: string;
  category: string;
  plan_id: string;
  plan_name: string;
  eligibility: string;
  icp_score: number;
  propensity_score: number | null;
  final_rank_score: number;
  contact_route: string;
  main_reason: string;
}

export interface ModelMetrics {
  model_name: string;
  task: string;
  roc_auc: number | null;
  precision: number | null;
  recall: number | null;
  f1: number | null;
  brier_score: number | null;
  confusion_matrix: number[][] | null;
}

export interface ProductMatch {
  customer_id: string;
  customer_name: string;
  city: string | null;
  eligibility: string;
  icp_score: number;
  fit_label: string;
  propensity_score: number | null;
  final_rank_score: number;
  recommended_channel: string;
  human_handoff: boolean;
  explanation: string;
}

