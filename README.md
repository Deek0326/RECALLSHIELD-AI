# RecallShield AI

RecallShield AI is a Snowflake ML-powered early-warning platform for healthcare manufacturing recall risk. It predicts whether product lots are likely to trigger a recall or serious quality event within 90 days by combining production data, quality tests, supplier history, environmental logs, distribution exposure, complaints, deviations, and CAPA records inside Snowflake.

Cortex is used where it matters most:

- **Cortex signal extraction:** converts complaint, CAPA, deviation, and supplier-quality text into structured ML features.
- **Evidence retrieval:** uses trial-friendly SQL keyword search, with an optional Cortex Search definition for non-trial accounts.
- **AI_COMPLETE:** generates QA investigation briefs and regulatory-style draft reports for human review.

## What It Demonstrates

- Snowflake-first healthcare manufacturing data model
- Snowflake ML-ready feature engineering for 90-day recall risk
- Recall risk labels: `LOW_RECALL_RISK`, `WATCHLIST`, `RECALL_RISK`
- Cortex text-to-feature extraction for unstructured quality documents
- Trial-friendly evidence retrieval, plus an optional Cortex Search path
- AI-generated QA investigation and regulatory draft reports
- Streamlit dashboard for QA, regulatory, and supplier-quality teams
- Evaluation metrics for high-risk precision, recall, false negatives, and business impact

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Run tests:

```bash
pytest
```

## Snowflake Setup

Run the SQL files in order from Snowsight:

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

## Project Pitch

RecallShield AI uses Snowflake ML to predict 90-day recall risk for healthcare manufacturing lots, while Cortex transforms unstructured quality documents into structured ML features, retrieves supporting evidence from CAPA/deviation/complaint records, and generates QA investigation and regulatory-style draft reports for human review.
