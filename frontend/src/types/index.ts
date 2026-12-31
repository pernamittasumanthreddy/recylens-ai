export type RoleCode =
  | 'super_admin'
  | 'recycling_center_manager'
  | 'material_inspector'
  | 'scrap_dealer'
  | 'customer';

export interface User {
  id: string;
  email: string;
  full_name: string;
  phone: string;
  job_title: string;
  department: string;
  role: string | null;
  role_code: RoleCode;
  role_name: string;
  organization: string | null;
  organization_name: string | null;
  recycling_center: string | null;
  recycling_center_name: string | null;
  preferred_unit: string;
  preferred_currency: string;
  bio: string;
  is_active: boolean;
  is_verified: boolean;
  date_joined: string;
  last_login: string | null;
}

export interface MaterialSubtype {
  id: string;
  category: string;
  category_code: string;
  category_name: string;
  code: string;
  name: string;
  resin_or_grade_code: string;
  description: string;
  typical_recovery_rate_pct: string;
  environmental_co2_saved_per_kg: string;
  current_rate_per_kg: string | null;
  processing_cost_per_kg: string | null;
}

export interface MaterialCategory {
  id: string;
  code: string;
  name: string;
  description: string;
  default_processing_cost_per_kg: string;
  color_hex: string;
  icon_name: string;
  handling_guidelines: string;
  is_hazardous: boolean;
  sort_order: number;
  subtype_count: number;
  subtypes: MaterialSubtype[];
}

export interface MaterialRate {
  id: string;
  subtype: string;
  subtype_code: string;
  subtype_name: string;
  category_code: string;
  category_name: string;
  rate_per_kg: string;
  processing_cost_per_kg: string;
  currency: string;
  source_label: string;
  notes: string;
  updated_by_name: string | null;
  updated_at: string;
}

export interface PipelineStepTrace {
  stage: string;
  label: string;
  duration_ms: number;
  status: string;
  detail?: string;
}

export interface AssessmentListItem {
  id: string;
  reference_code: string;
  title: string;
  status: string;
  category: string;
  category_code: string;
  category_name: string;
  category_color: string;
  subtype: string;
  subtype_code: string;
  subtype_name: string;
  classification_confidence: number;
  confidence_band: string;
  uncertainty_warning: boolean;
  was_manually_corrected: boolean;
  quality_score: string;
  quality_grade: string;
  net_weight_kg: string;
  gross_value: string;
  estimated_net_value: string;
  currency: string;
  recommendation_method: string;
  user_name: string;
  image_url: string | null;
  total_processing_ms: number;
  created_at: string;
}

export interface AssessmentDetail extends AssessmentListItem {
  organization_name: string | null;
  recycling_center_name: string | null;
  predicted_category_code: string;
  predicted_subtype_code: string;
  class_probabilities: Record<string, number>;
  component_predictions: Record<string, string | number>;
  classifier_model_version: string;
  classifier_is_dev_model: boolean;
  uncertainty_message: string;
  pipeline_trace: PipelineStepTrace[];
  notes: string;
  updated_at: string;
  image: {
    id: string;
    url: string;
    original_filename: string;
    file_size_bytes: number;
    width: number;
    height: number;
    mime_type: string;
    sha256_hash: string;
    preprocessing_meta: Record<string, unknown>;
  } | null;
  quality: {
    overall_score: string;
    quality_grade: string;
    rate_multiplier: string;
    estimated_recoverable_pct: string;
    contamination_pct: string;
    dirt_dust_level: string;
    moisture_level: string;
    damage_level: string;
    estimated_purity_pct: string;
    mixed_materials_detected: boolean;
    reusable_condition: boolean;
    surface_condition: string;
    measured_physically: boolean;
    inspector_notes: string;
    visual_indicators: Record<string, number | boolean>;
    factor_breakdown: Record<string, number | null>;
    data_provenance_notice: string;
  };
  quantity: {
    entered_value: string;
    entered_unit: string;
    gross_weight_kg: string;
    packaging_weight_kg: string;
    net_weight_kg: string;
    item_count: number;
    dimensions_text: string;
    contamination_pct: string;
  };
  valuation: {
    prediction_source: string;
    model_version: string;
    model_algorithm: string;
    is_development_model: boolean;
    rate_source: string;
    currency: string;
    base_material_rate_per_kg: string;
    quality_multiplier: string;
    quality_adjusted_rate_per_kg: string;
    processing_cost_per_kg: string;
    recovery_efficiency: string;
    recoverable_pct: string;
    recoverable_weight_kg: string;
    material_loss_kg: string;
    gross_material_value: string;
    processing_cost: string;
    formula_net_value: string;
    estimated_net_recovery_value: string;
    confidence_range_low: string;
    confidence_range_high: string;
    formula_breakdown: Record<string, string>;
    disclaimer: string;
  };
  recommendation: {
    method: string;
    method_label: string;
    priority: string;
    reason: string;
    estimated_recoverable_pct: string;
    estimated_material_loss_pct: string;
    quality_improvement_tips: string[];
    safety_notes: string;
    downstream_applications: string[];
    rule_code: string;
  };
}

export interface DashboardOverview {
  kpis: {
    total_assessments: number;
    total_estimated_value: number;
    total_gross_value: number;
    total_weight_kg: number;
    total_recoverable_kg: number;
    avg_quality_score: number;
    avg_classification_confidence: number;
    estimated_co2e_saved_kg: number;
    inventory_stock_kg: number;
    total_sales_revenue: number;
    total_purchase_spend: number;
  };
  category_distribution: Array<{
    code: string;
    name: string;
    color: string;
    count: number;
    total_value: number;
    total_weight_kg: number;
    avg_quality: number;
  }>;
  quality_distribution: Array<{ grade: string; label: string; count: number }>;
  recovery_breakdown: Array<{ method: string; label: string; count: number; total_value: number }>;
  value_trends: Array<{ date: string; value: number; weight_kg: number; count: number }>;
  recent_activity: AssessmentListItem[];
  high_value_discoveries: AssessmentListItem[];
  model_summary: {
    classification_active: boolean;
    classification_version: string | null;
    classification_accuracy: number | null;
    classification_is_dev: boolean | null;
    regression_active: boolean;
    regression_version: string | null;
    regression_algorithm: string | null;
    regression_r2: number | null;
    regression_is_dev: boolean | null;
  };
}

export interface PaginatedResponse<T> {
  count: number;
  total_pages: number;
  current_page: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface InventoryItem {
  id: string;
  center_name: string;
  subtype_code: string;
  subtype_name: string;
  category_code: string;
  category_name: string;
  quantity_kg: string;
  reserved_kg: string;
  available_kg: number;
  reorder_threshold_kg: string;
  storage_location: string;
  last_quality_grade: string;
  estimated_unit_value: string;
  estimated_total_value: number;
  updated_at: string;
}

export interface MaterialBatch {
  id: string;
  batch_code: string;
  center_name: string;
  category_name: string;
  subtype_name: string;
  total_weight_kg: string;
  average_quality_score: string;
  estimated_value: string;
  currency: string;
  status: string;
  storage_bay: string;
  assessment_count: number;
  created_at: string;
}

export interface TransactionRecord {
  id: string;
  tx_code: string;
  tx_type: 'purchase' | 'sale' | 'adjustment';
  status: string;
  subtype: string;
  subtype_name: string;
  category_name: string;
  center_name: string | null;
  dealer_name: string | null;
  weight_kg: string;
  unit_price_per_kg: string;
  total_amount: string;
  currency: string;
  counterparty_name: string;
  notes: string;
  recorded_by_name: string | null;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  level: 'info' | 'success' | 'warning' | 'alert';
  category: string;
  link: string;
  is_read: boolean;
  created_at: string;
}

export interface AuditLogItem {
  id: string;
  user_email: string;
  user_name: string;
  action: string;
  resource_type: string;
  resource_id: string;
  description: string;
  ip_address: string | null;
  created_at: string;
}

export interface ModelIntelligenceOverview {
  available_backends: Record<string, boolean>;
  classification: {
    active_version: string | null;
    active_model: {
      version: string;
      algorithm: string;
      is_development_data: boolean;
      dataset_source: string;
      registered_at: string;
      metrics: {
        accuracy: number;
        precision_macro: number;
        recall_macro: number;
        f1_macro: number;
        cnn_only_accuracy: number;
        class_names: string[];
        confusion_matrix: number[][];
        training_history: {
          train_loss: number[];
          train_accuracy: number[];
          val_loss: number[];
          val_accuracy: number[];
        };
        dataset_distribution: Record<string, number>;
        held_out_test_count: number;
        augmented_train_count: number;
      };
    } | null;
    history_count: number;
  };
  regression: {
    active_version: string | null;
    active_model: {
      version: string;
      algorithm: string;
      is_development_data: boolean;
      dataset_source: string;
      registered_at: string;
      metrics: {
        selected_key: string;
        selected_name: string;
        selection_explanation: string;
        best_metrics: {
          r2_score: number;
          cv_r2_mean: number;
          mae: number;
          mse: number;
          rmse: number;
        };
        comparison: Array<{
          key: string;
          name: string;
          r2_score: number;
          cv_r2_mean: number;
          cv_r2_std: number;
          mae: number;
          mse: number;
          rmse: number;
        }>;
        sample_count: number;
      };
    } | null;
    history_count: number;
  };
  feedback_corrections_count: number;
}
