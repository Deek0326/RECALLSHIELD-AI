USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

-- Trial accounts may not have access to the embedding function used internally by
-- Cortex Search. This SQL-only fallback keeps evidence retrieval available without
-- calling EMBED_TEXT_768.
CREATE OR REPLACE VIEW VW_LOT_EVIDENCE_SEARCH AS
SELECT
  source_id,
  source_type,
  lot_id,
  text,
  created_at
FROM VW_QUALITY_TEXT_CORPUS;

CREATE OR REPLACE FUNCTION SEARCH_LOT_EVIDENCE(
  QUERY_TEXT STRING,
  FILTER_LOT_ID STRING,
  RESULT_LIMIT NUMBER
)
RETURNS TABLE (
  SOURCE_ID STRING,
  SOURCE_TYPE STRING,
  LOT_ID STRING,
  TEXT STRING,
  CREATED_AT DATE,
  SCORE NUMBER
)
AS
$$
  SELECT
    source_id,
    source_type,
    lot_id,
    text,
    created_at,
    score
  FROM (
    SELECT
      source_id,
      source_type,
      lot_id,
      text,
      created_at,
      IFF(NULLIF(TRIM(QUERY_TEXT), '') IS NULL, 0, IFF(LOWER(text) LIKE '%' || LOWER(TRIM(QUERY_TEXT)) || '%', 10, 0))
        + IFF(NULLIF(TRIM(QUERY_TEXT), '') IS NULL, 0, IFF(LOWER(source_type) LIKE '%' || LOWER(TRIM(QUERY_TEXT)) || '%', 3, 0))
        + IFF(NULLIF(TRIM(QUERY_TEXT), '') IS NULL, 0, IFF(LOWER(lot_id) LIKE '%' || LOWER(TRIM(QUERY_TEXT)) || '%', 3, 0))
        + IFF(FILTER_LOT_ID IS NOT NULL AND lot_id = FILTER_LOT_ID, 5, 0) AS score
    FROM VW_LOT_EVIDENCE_SEARCH
    WHERE (FILTER_LOT_ID IS NULL OR lot_id = FILTER_LOT_ID)
      AND (
        NULLIF(TRIM(QUERY_TEXT), '') IS NULL
        OR LOWER(text) LIKE '%' || LOWER(TRIM(QUERY_TEXT)) || '%'
        OR LOWER(source_type) LIKE '%' || LOWER(TRIM(QUERY_TEXT)) || '%'
        OR LOWER(lot_id) LIKE '%' || LOWER(TRIM(QUERY_TEXT)) || '%'
      )
  )
  QUALIFY ROW_NUMBER() OVER (
    ORDER BY score DESC, created_at DESC, source_id
  ) <= COALESCE(RESULT_LIMIT, 10)
$$;

-- Optional full Cortex Search version for non-trial accounts:
-- CREATE OR REPLACE CORTEX SEARCH SERVICE LOT_EVIDENCE_SEARCH
--   ON text
--   ATTRIBUTES source_type, lot_id
--   WAREHOUSE = RECALLSHIELD_WH
--   TARGET_LAG = '1 hour'
--   AS
--   SELECT source_id, source_type, lot_id, text, created_at
--   FROM VW_QUALITY_TEXT_CORPUS;
