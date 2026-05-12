USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

-- Trial-friendly scoring procedure. This is an interpretable baseline that
-- mirrors the local demo and can be replaced by a Snowpark ML classifier.
CREATE OR REPLACE PROCEDURE SCORE_RECALL_RISK_BASELINE()
RETURNS STRING
LANGUAGE SQL
AS
$$
BEGIN
  DELETE FROM LOT_RECALL_RISK_SCORES;

  INSERT INTO LOT_RECALL_RISK_SCORES
  SELECT
    lot_id,
    CASE
      WHEN recall_risk_probability >= 0.74 THEN 'RECALL_RISK'
      WHEN recall_risk_probability >= 0.38 THEN 'WATCHLIST'
      ELSE 'LOW_RECALL_RISK'
    END,
    recall_risk_probability,
    risk_score_points,
    top_risk_drivers,
    CASE
      WHEN recall_risk_probability >= 0.74 THEN 'QUARANTINE_AND_QA_REVIEW'
      WHEN recall_risk_probability >= 0.38 THEN 'EXPANDED_SAMPLING'
      ELSE 'MONITOR'
    END,
    'snowflake_ml_baseline_v1',
    CURRENT_TIMESTAMP()
  FROM (
    SELECT
      *,
      ROUND(1 / (1 + EXP(-((risk_score_points - 62) / 13))), 4) AS recall_risk_probability,
      ARRAY_TO_STRING(ARRAY_CONSTRUCT_COMPACT(
        IFF(supplier_defect_rate_180d >= 0.055, 'supplier defect rate above threshold', NULL),
        IFF(material_lot_prior_nc_count >= 2, material_lot_prior_nc_count || ' prior material-lot nonconformances', NULL),
        IFF(temperature_excursion_minutes >= 45, temperature_excursion_minutes || ' temperature excursion minutes', NULL),
        IFF(package_leak_test_failures >= 2, package_leak_test_failures || ' package leak test failures', NULL),
        IFF(cortex_risk_signal_score >= 45, 'Cortex text signals show repeated quality concerns', NULL),
        IFF(patient_safety_mentions > 0, 'patient-safety language in quality documents', NULL)
      ), '; ') AS top_risk_drivers
    FROM (
      SELECT
        *,
        LEAST(100,
          5
          + IFF(supplier_defect_rate_180d >= 0.055, 24, 0)
          + GREATEST(0, 90 - supplier_audit_score) / 2
          + material_lot_prior_nc_count * 8
          + LEAST(18, line_downtime_minutes / 12)
          + LEAST(14, line_changeover_count * 4)
          + IFF(sterility_test_margin <= 0.08, 20, 0)
          + LEAST(16, bioburden_count / 12)
          + LEAST(20, seal_strength_stddev * 1.6)
          + package_leak_test_failures * 7
          + inspection_failure_count * 5
          + LEAST(20, temperature_excursion_minutes / 12)
          + LEAST(16, humidity_excursion_minutes / 14)
          + deviation_count_30d * 5
          + open_capa_count * 7
          + LEAST(24, cortex_risk_signal_score / 4)
          + IFF(distribution_region_count >= 7, 8, 0)
        ) AS risk_score_points
      FROM VW_LOT_RECALL_RISK_FEATURES
    )
  );

  RETURN 'Recall risk scores refreshed';
END;
$$;

CALL SCORE_RECALL_RISK_BASELINE();

-- Snowflake ML training path:
-- Train a multiclass classifier from VW_LOT_RECALL_RISK_FEATURES with target RECALL_RISK_LABEL.
-- Recommended production path: Snowpark ML notebook + Model Registry + batch scoring into LOT_RECALL_RISK_SCORES.
