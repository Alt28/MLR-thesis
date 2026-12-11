export type TransportMode = 'all' | 'bus' | 'train' | 'unspecified'
export type Cell = string | number | boolean | null
export type Row = Record<string, Cell>
export const SCHEMA_VERSION = "station-calendar-v2"
export interface ResearchConfig {
  schema_version: string; classification_approved: boolean; observed_targets_confirmed: boolean; prediction_inputs_available: boolean;
  test_size: number; random_state: number; split_method: 'random' | 'grouped'; split_group_column: string;
  iqr_multiplier: number; iqr_columns: string[]; iqr_treatment?: "cap" | "review"; interaction_selection?: "automatic" | "manual";
  pairwise_interactions: string[][]; higher_order_interactions: string[][];
  center_interactions?: boolean; hierarchical_interactions?: boolean; cv_folds?: number; cv_repeats?: number;
  category_severity: Record<string, Record<string, number>>;
  category_scoring?: 'automatic' | 'manual';
  numerical_directions: Record<string, 'higher' | 'lower' | null>;
  vehicle_frequency_unit: string;
  research_notes?: Record<string, string>;
  wait_thresholds: number[]; station_thresholds: number[]; negative_wait_rule: string;
  severity_basis?: 'adjusted' | 'marginal';
}
export interface Experiment {
  compatible: boolean; transport_mode: string; schema_version: string;
  id: string; name: string; created: string; revision: number;
  status: 'ready' | 'running' | 'partial' | 'complete' | 'error'; error: string | null;
  approved: boolean; config: ResearchConfig; records: number; training: number; reviewed_training: number;
  test: number; flagged: number; reviewed: number; metadata: string[]; trained: string[];
  metrics: { Model: string; MSE: number; RMSE: number; MAE?: number | null; R2?: number | null }[];
  mode_metrics: Row[];
  validation?: {
    available: boolean; heldout: Row[]; cv_summary: Row[]; cv_test: Row[];
    cv_design: {design?: string; folds?: number; repeats?: number; fitted_folds?: number};
    classification: Row[]; notes: string[];
  };
  station_aggregation: {
    available: boolean; grouping_column: string; reason: string | null;
    station_count: number; ungrouped_records: number; aggregation?: string;
  };
  comparison: Row[]; conclusion: string | null; warnings: string[];
  provenance?: {status: 'prototype' | 'recorded_declared' | 'undocumented'; message: string; workbook_declares_prototype: boolean; workbook_notes: Record<string, string>[]; researcher_notes: Record<string, string>};
  transport?: {column: string | null; dataset_counts: Record<'bus' | 'train' | 'unspecified', number>; test_counts: Record<'bus' | 'train' | 'unspecified', number>; source: string};
  study_available?: boolean; study_metrics?: Row[]; study_comparisons?: Row[]; research_protocol?: {interaction_only_terms?: string[][]};
  classification_version?: number; classification_stale?: boolean;
  distribution: Record<string, number>; evidence: Row[]; thresholds: Row[]; figures: string[]; export_ready: boolean;
}
export interface ExperimentListItem { id: string; name: string; created: string; revision: number; status: Experiment['status']; compatible: boolean; transport_mode: string }
export interface DatasetInspection {
  purpose: 'training' | 'prediction' | 'source_review'; rows: number; recorded_waits: number; unknown_waits: number;
  missing_predictors: Record<string, number>; source_notes: string[];
  target_column_present: boolean; schema_version: string; preview: Row[]; all_rows?: Row[] | null; columns: string[]; transport_mode: string; warnings: string[];
}
export interface TableResult { columns: string[]; rows: Row[]; total: number; offset: number }
export interface PredictionOutput {
  columns: string[]; rows: Row[]; station_summary: Row[];
  station_aggregation: {
    available: boolean; grouping_column: string; reason: string | null;
    station_count: number; ungrouped_records: number; aggregation?: string;
  };
  experiment_id: string; model_revision: number;
  sop_summary?: PredictionSOPSummary;
}
export interface PredictionSOPSummary {
  rows: number;
  sop1: {predictor: string; lower: number; upper: number; above: number; below: number; max_value: number | null}[];
  sop1_waits?: {without_mean: number; with_mean: number; without_min: number; with_min: number; without_max: number; with_max: number;
    capped_rows: number; without_capped_mean: number | null; with_capped_mean: number | null; mean_abs_change: number; max_abs_change: number} | null;
  /** Traditional MLR against the same model with interaction terms, both without IQR control. */
  sop2: {traditional_mean: number; interaction_mean: number; mean_abs_difference: number; max_abs_difference: number; share_over_one_minute: number} | null;
  sop3: {enhanced_counts: Record<string, number>; traditional_mean: number | null; same_condition_pct: number | null};
  /** Present only when the uploaded file records Actual Waiting Time on every row. */
  evaluation?: PredictionEvaluation | null;
}
export type ErrorMetrics = {MSE: number | null; RMSE: number | null; MAE: number | null; R2: number | null}
export type Agreement = {exact: number | null; within_one: number | null; kappa: number | null}
export interface PredictionEvaluation {
  rows: number;
  excluded_training_rows: number;
  arms: Partial<Record<'A' | 'B' | 'D' | 'C', ErrorMetrics>>;
  tests: Record<string, Record<string, number | null>>;
  classification: Partial<Record<'traditional' | 'enhanced', Agreement>>;
}
export const PREDICTORS = ['Passenger Volume', 'Vehicle Frequency', 'Station / Stop', 'Time of Day', 'Day of Week', 'Month of Year']
export const CATEGORICAL = ['Station / Stop', 'Time of Day', 'Day of Week', 'Month of Year']
export const NUMERICAL = ['Passenger Volume', 'Vehicle Frequency']
export const TARGET = 'Actual Waiting Time'
export const LABELS = ['Normal Operation', 'Minor Delay', 'Moderate Delay', 'Severe Delay']
