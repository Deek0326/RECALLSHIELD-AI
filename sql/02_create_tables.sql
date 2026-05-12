USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

CREATE OR REPLACE TABLE SUPPLIERS (
  supplier_id STRING,
  supplier_name STRING,
  region STRING,
  supplier_defect_rate_180d FLOAT,
  supplier_audit_score NUMBER
);

CREATE OR REPLACE TABLE MATERIAL_LOTS (
  material_lot_id STRING,
  supplier_id STRING,
  material_type STRING,
  received_date DATE,
  material_lot_prior_nc_count NUMBER
);

CREATE OR REPLACE TABLE PRODUCT_LOTS (
  lot_id STRING,
  product_family STRING,
  material_lot_id STRING,
  produced_on DATE,
  release_date DATE,
  units_produced NUMBER,
  units_shipped NUMBER,
  distribution_region_count NUMBER
);

CREATE OR REPLACE TABLE PRODUCTION_RUNS (
  run_id STRING,
  lot_id STRING,
  line_id STRING,
  operator_shift STRING,
  line_downtime_minutes NUMBER,
  line_changeover_count NUMBER,
  batch_size NUMBER
);

CREATE OR REPLACE TABLE QUALITY_TESTS (
  test_id STRING,
  lot_id STRING,
  sterility_test_margin FLOAT,
  bioburden_count NUMBER,
  package_seal_strength_avg FLOAT,
  seal_strength_stddev FLOAT,
  package_leak_test_failures NUMBER,
  inspection_failure_count NUMBER
);

CREATE OR REPLACE TABLE ENVIRONMENTAL_LOGS (
  environment_log_id STRING,
  lot_id STRING,
  temperature_excursion_minutes NUMBER,
  humidity_excursion_minutes NUMBER,
  max_temperature_c FLOAT
);

CREATE OR REPLACE TABLE DISTRIBUTION_EXPOSURE (
  distribution_id STRING,
  lot_id STRING,
  units_shipped NUMBER,
  distribution_region_count NUMBER,
  days_since_release NUMBER
);

CREATE OR REPLACE TABLE COMPLAINTS (
  complaint_id STRING,
  lot_id STRING,
  complaint_date DATE,
  severity STRING,
  complaint_text STRING
);

CREATE OR REPLACE TABLE DEVIATION_REPORTS (
  deviation_id STRING,
  lot_id STRING,
  opened_date DATE,
  deviation_text STRING
);

CREATE OR REPLACE TABLE CAPA_RECORDS (
  capa_id STRING,
  lot_id STRING,
  opened_date DATE,
  status STRING,
  capa_text STRING
);

CREATE OR REPLACE TABLE QUALITY_EVENTS (
  lot_id STRING,
  recall_risk_label STRING,
  serious_quality_event_90d BOOLEAN,
  event_type STRING
);

CREATE OR REPLACE TABLE CORTEX_QUALITY_SIGNALS (
  lot_id STRING,
  quality_document_count NUMBER,
  seal_failure_mentions NUMBER,
  sterility_mentions NUMBER,
  contamination_mentions NUMBER,
  supplier_issue_mentions NUMBER,
  temperature_mentions NUMBER,
  patient_safety_mentions NUMBER,
  complaint_severity_score NUMBER,
  cortex_risk_signal_score NUMBER,
  refreshed_at TIMESTAMP_NTZ
);

CREATE OR REPLACE TABLE LOT_RECALL_RISK_SCORES (
  lot_id STRING,
  predicted_recall_risk STRING,
  recall_risk_probability FLOAT,
  risk_score_points NUMBER,
  top_risk_drivers STRING,
  recommended_action STRING,
  model_version STRING,
  scored_at TIMESTAMP_NTZ
);

CREATE OR REPLACE TABLE QA_INVESTIGATION_BRIEFS (
  brief_id STRING,
  lot_id STRING,
  quality_brief STRING,
  regulatory_draft STRING,
  supporting_evidence STRING,
  recommended_action STRING,
  generated_at TIMESTAMP_NTZ
);

CREATE OR REPLACE TABLE QA_DECISIONS (
  decision_id STRING,
  lot_id STRING,
  qa_decision STRING,
  reviewer_notes STRING,
  reviewed_at TIMESTAMP_NTZ
);
