USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

CREATE OR REPLACE VIEW VW_MODEL_EVALUATION AS
SELECT
  COUNT(*) AS scored_lots,
  AVG(IFF(predicted_recall_risk = recall_risk_label, 1, 0)) AS accuracy,
  DIV0(SUM(IFF(predicted_recall_risk = 'RECALL_RISK' AND recall_risk_label = 'RECALL_RISK', 1, 0)),
       SUM(IFF(predicted_recall_risk = 'RECALL_RISK', 1, 0))) AS recall_risk_precision,
  DIV0(SUM(IFF(predicted_recall_risk = 'RECALL_RISK' AND recall_risk_label = 'RECALL_RISK', 1, 0)),
       SUM(IFF(recall_risk_label = 'RECALL_RISK', 1, 0))) AS recall_risk_recall,
  AVG(recall_risk_probability) AS avg_recall_risk_probability
FROM VW_RECALL_RISK_WATCHLIST;

CREATE OR REPLACE VIEW VW_REGULATORY_IMPACT AS
SELECT
  predicted_recall_risk,
  COUNT(*) AS lot_count,
  SUM(units_shipped) AS units_exposed,
  SUM(IFF(predicted_recall_risk = 'RECALL_RISK', units_shipped * 3.75, 0)) AS estimated_recall_cost_avoided
FROM VW_RECALL_RISK_WATCHLIST
GROUP BY predicted_recall_risk;
