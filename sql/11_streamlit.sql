USE DATABASE RECALLSHIELD_AI;
USE SCHEMA QUALITY;

CREATE STAGE IF NOT EXISTS APP_STAGE
  DIRECTORY = (ENABLE = TRUE);

-- Upload only app.py, environment.yml, and the src/ folder to @APP_STAGE before
-- running CREATE STREAMLIT. Do not upload requirements.txt or pyproject.toml;
-- those can make Snowflake try to install from PyPI, which trial accounts cannot
-- reach without an External Access Integration. If APP_STAGE is owned by another
-- role, ask an admin to run:
-- GRANT READ ON STAGE RECALLSHIELD_AI.QUALITY.APP_STAGE TO ROLE <STREAMLIT_OWNER_ROLE>;

CREATE OR REPLACE STREAMLIT RECALLSHIELD_APP
  ROOT_LOCATION = '@RECALLSHIELD_AI.QUALITY.APP_STAGE'
  MAIN_FILE = 'app.py'
  QUERY_WAREHOUSE = RECALLSHIELD_WH
  TITLE = 'RecallShield AI';
