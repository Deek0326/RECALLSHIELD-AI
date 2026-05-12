USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

CREATE OR REPLACE VIEW VW_LOT_RECALL_RISK_FEATURES AS
SELECT
  l.lot_id,
  l.product_family,
  s.supplier_id,
  s.supplier_name,
  ml.material_lot_id,
  ml.material_type,
  s.region,
  pr.line_id,
  pr.operator_shift,
  s.supplier_defect_rate_180d,
  s.supplier_audit_score,
  ml.material_lot_prior_nc_count,
  pr.line_downtime_minutes,
  pr.line_changeover_count,
  pr.batch_size,
  qt.sterility_test_margin,
  qt.bioburden_count,
  qt.seal_strength_stddev,
  qt.package_leak_test_failures,
  qt.inspection_failure_count,
  env.temperature_excursion_minutes,
  env.humidity_excursion_minutes,
  de.units_shipped,
  de.distribution_region_count,
  de.days_since_release,
  COALESCE(cc.complaint_count_90d, 0) AS complaint_count_90d,
  COALESCE(dc.deviation_count_30d, 0) AS deviation_count_30d,
  COALESCE(cap.open_capa_count, 0) AS open_capa_count,
  COALESCE(sig.quality_document_count, 0) AS quality_document_count,
  COALESCE(sig.seal_failure_mentions, 0) AS seal_failure_mentions,
  COALESCE(sig.sterility_mentions, 0) AS sterility_mentions,
  COALESCE(sig.contamination_mentions, 0) AS contamination_mentions,
  COALESCE(sig.supplier_issue_mentions, 0) AS supplier_issue_mentions,
  COALESCE(sig.temperature_mentions, 0) AS temperature_mentions,
  COALESCE(sig.patient_safety_mentions, 0) AS patient_safety_mentions,
  COALESCE(sig.complaint_severity_score, 0) AS complaint_severity_score,
  COALESCE(sig.cortex_risk_signal_score, 0) AS cortex_risk_signal_score,
  qe.event_type,
  qe.recall_risk_label
FROM PRODUCT_LOTS l
JOIN MATERIAL_LOTS ml ON l.material_lot_id = ml.material_lot_id
JOIN SUPPLIERS s ON ml.supplier_id = s.supplier_id
JOIN PRODUCTION_RUNS pr ON l.lot_id = pr.lot_id
JOIN QUALITY_TESTS qt ON l.lot_id = qt.lot_id
JOIN ENVIRONMENTAL_LOGS env ON l.lot_id = env.lot_id
JOIN DISTRIBUTION_EXPOSURE de ON l.lot_id = de.lot_id
JOIN QUALITY_EVENTS qe ON l.lot_id = qe.lot_id
LEFT JOIN (SELECT lot_id, COUNT(*) AS complaint_count_90d FROM COMPLAINTS GROUP BY lot_id) cc ON l.lot_id = cc.lot_id
LEFT JOIN (SELECT lot_id, COUNT(*) AS deviation_count_30d FROM DEVIATION_REPORTS GROUP BY lot_id) dc ON l.lot_id = dc.lot_id
LEFT JOIN (SELECT lot_id, COUNT(*) AS open_capa_count FROM CAPA_RECORDS WHERE status <> 'closed' GROUP BY lot_id) cap ON l.lot_id = cap.lot_id
LEFT JOIN CORTEX_QUALITY_SIGNALS sig ON l.lot_id = sig.lot_id;

CREATE OR REPLACE VIEW VW_RECALL_RISK_WATCHLIST AS
SELECT f.*, s.predicted_recall_risk, s.recall_risk_probability, s.risk_score_points,
       s.top_risk_drivers, s.recommended_action, s.model_version, s.scored_at
FROM VW_LOT_RECALL_RISK_FEATURES f
LEFT JOIN LOT_RECALL_RISK_SCORES s USING (lot_id);
