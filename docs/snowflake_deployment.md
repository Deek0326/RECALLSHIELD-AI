# Snowflake Deployment

Run SQL files in order:

```sql
sql/01_setup.sql
sql/02_create_tables.sql
sql/03_seed_data.sql
sql/04_cortex_signal_extraction.sql
sql/05_feature_views.sql
sql/06_train_and_score_model.sql
sql/07_cortex_search.sql
sql/08_ai_quality_briefs.sql
sql/09_evaluation.sql
sql/10_tasks.sql
sql/11_streamlit.sql
```

Trial-friendly run:

```sql
CALL REFRESH_CORTEX_QUALITY_SIGNALS();
CALL SCORE_RECALL_RISK_BASELINE();
CALL GENERATE_RULE_QA_BRIEFS();
```

`sql/07_cortex_search.sql` creates a SQL keyword-search fallback because trial accounts may not have access to the embedding function used internally by Cortex Search.

Before running `sql/11_streamlit.sql`, upload these project files to `@RECALLSHIELD_AI.QUALITY.APP_STAGE`:

- `app.py`
- `environment.yml`
- `src/recallshield/*.py`

Do not upload `requirements.txt` or `pyproject.toml` to the Streamlit stage root. Those files can make Snowflake try to install packages from PyPI, which requires an External Access Integration and often is not enabled on trial accounts.

Cortex run:

```sql
CALL GENERATE_QA_BRIEFS();
```

Use the baseline scoring procedure first. Later, replace it with a Snowpark ML notebook that trains a multiclass classifier from `VW_LOT_RECALL_RISK_FEATURES`.
