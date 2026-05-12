USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

CREATE OR REPLACE VIEW VW_QUALITY_TEXT_CORPUS AS
SELECT complaint_id AS source_id, 'complaint' AS source_type, lot_id, complaint_text AS text, complaint_date AS created_at
FROM COMPLAINTS
UNION ALL
SELECT deviation_id, 'deviation', lot_id, deviation_text, opened_date
FROM DEVIATION_REPORTS
UNION ALL
SELECT capa_id, 'capa', lot_id, capa_text, opened_date
FROM CAPA_RECORDS;

CREATE OR REPLACE PROCEDURE REFRESH_CORTEX_QUALITY_SIGNALS()
RETURNS STRING
LANGUAGE SQL
AS
$$
BEGIN
  DELETE FROM CORTEX_QUALITY_SIGNALS;

  -- Trial-friendly extraction using transparent keyword signals.
  -- In full Cortex mode, replace or enrich these fields with AI_COMPLETE JSON extraction.
  INSERT INTO CORTEX_QUALITY_SIGNALS
  SELECT
    q.lot_id,
    COUNT(*) AS quality_document_count,
    SUM(REGEXP_COUNT(LOWER(text), 'seal|leak|leakage|sterile barrier')) AS seal_failure_mentions,
    SUM(REGEXP_COUNT(LOWER(text), 'sterility|bioburden|sterile')) AS sterility_mentions,
    SUM(REGEXP_COUNT(LOWER(text), 'particulate|contamination|foreign material')) AS contamination_mentions,
    SUM(REGEXP_COUNT(LOWER(text), 'supplier|nonconformance|material lot')) AS supplier_issue_mentions,
    SUM(REGEXP_COUNT(LOWER(text), 'temperature|validated range|excursion')) AS temperature_mentions,
    SUM(REGEXP_COUNT(LOWER(text), 'patient safety|serious|field failure')) AS patient_safety_mentions,
    SUM(CASE LOWER(COALESCE(c.severity, ''))
      WHEN 'low' THEN 1
      WHEN 'medium' THEN 2
      WHEN 'high' THEN 4
      WHEN 'critical' THEN 6
      ELSE 0
    END) AS complaint_severity_score,
    LEAST(
      100,
      seal_failure_mentions * 12
      + sterility_mentions * 10
      + contamination_mentions * 9
      + supplier_issue_mentions * 7
      + temperature_mentions * 7
      + patient_safety_mentions * 15
      + complaint_severity_score * 6
    ) AS cortex_risk_signal_score,
    CURRENT_TIMESTAMP()
  FROM VW_QUALITY_TEXT_CORPUS q
  LEFT JOIN COMPLAINTS c
    ON q.source_type = 'complaint'
    AND q.source_id = c.complaint_id
  GROUP BY q.lot_id;

  RETURN 'Cortex quality signals refreshed';
END;
$$;

CALL REFRESH_CORTEX_QUALITY_SIGNALS();

-- Cortex structured extraction prompt pattern:
-- SELECT AI_COMPLETE(
--   'claude-4-sonnet',
--   'Extract JSON quality risk signals from this text. Return defect_type, severity, patient_safety_signal, repeat_theme, recommended_routing: ' || text
-- )
-- FROM VW_QUALITY_TEXT_CORPUS;
