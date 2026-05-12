USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

CREATE OR REPLACE PROCEDURE GENERATE_QA_BRIEFS()
RETURNS STRING
LANGUAGE SQL
AS
$$
BEGIN
  DELETE FROM QA_INVESTIGATION_BRIEFS;

  INSERT INTO QA_INVESTIGATION_BRIEFS
  SELECT
    UUID_STRING(),
    w.lot_id,
    AI_COMPLETE(
      'claude-4-sonnet',
      'You are assisting a healthcare manufacturing QA team. Create a concise investigation brief for human review. ' ||
      'Do not make a regulatory decision. Lot: ' || w.lot_id ||
      '. Product: ' || w.product_family ||
      '. Predicted recall risk: ' || w.predicted_recall_risk ||
      '. Probability: ' || w.recall_risk_probability ||
      '. Drivers: ' || COALESCE(w.top_risk_drivers, 'none') ||
      '. Evidence: ' || COALESCE(e.evidence_text, 'none') ||
      '. Recommended action: ' || w.recommended_action
    ) AS quality_brief,
    AI_COMPLETE(
      'claude-4-sonnet',
      'Draft an internal regulatory-style quality summary with sections: affected lot, evidence reviewed, risk assessment, containment recommendation, and required QA review. ' ||
      'Lot: ' || w.lot_id || '. Evidence: ' || COALESCE(e.evidence_text, 'none')
    ) AS regulatory_draft,
    COALESCE(e.evidence_text, ''),
    w.recommended_action,
    CURRENT_TIMESTAMP()
  FROM VW_RECALL_RISK_WATCHLIST w
  LEFT JOIN (
    SELECT lot_id, LISTAGG(text, ' | ') AS evidence_text
    FROM VW_QUALITY_TEXT_CORPUS
    GROUP BY lot_id
  ) e USING (lot_id)
  WHERE w.predicted_recall_risk IN ('WATCHLIST', 'RECALL_RISK');

  RETURN 'QA briefs generated';
END;
$$;

CREATE OR REPLACE PROCEDURE GENERATE_RULE_QA_BRIEFS()
RETURNS STRING
LANGUAGE SQL
AS
$$
BEGIN
  DELETE FROM QA_INVESTIGATION_BRIEFS;

  INSERT INTO QA_INVESTIGATION_BRIEFS
  SELECT
    UUID_STRING(),
    lot_id,
    'Lot ' || lot_id || ' is predicted as ' || predicted_recall_risk ||
      ' with ' || TO_VARCHAR(ROUND(recall_risk_probability * 100, 1)) || '% probability. Drivers: ' ||
      COALESCE(top_risk_drivers, 'none') || '. Recommended action: ' || recommended_action || '.',
    'Internal draft: review affected lot ' || lot_id || ', verify evidence, document containment decision, and require QA approval.',
    '',
    recommended_action,
    CURRENT_TIMESTAMP()
  FROM VW_RECALL_RISK_WATCHLIST
  WHERE predicted_recall_risk IN ('WATCHLIST', 'RECALL_RISK');

  RETURN 'Rule QA briefs generated';
END;
$$;
