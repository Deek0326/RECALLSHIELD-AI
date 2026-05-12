from __future__ import annotations

import os
import sys
from pathlib import Path

try:
    ROOT = Path(__file__).resolve().parent
except NameError:
    ROOT = Path(os.getcwd())
SRC = ROOT / "src"
if SRC.exists() and str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

SIS_SRC = Path(os.getcwd()) / "src"
if SIS_SRC.exists() and str(SIS_SRC) not in sys.path:
    sys.path.insert(0, str(SIS_SRC))

import pandas as pd
import plotly.express as px
import streamlit as st

from recallshield.demo_data import as_tables, build_demo_dataset
from recallshield.evaluation import business_impact, confusion_matrix_frame, model_metrics
from recallshield.features import build_lot_features
from recallshield.model import score_lots, train_demo_model
from recallshield.search import evidence_for_lot
from recallshield.snowflake_client import SnowflakeUnavailable, load_snowflake_watchlist


st.set_page_config(page_title="RecallShield AI", layout="wide")


@st.cache_data(show_spinner=False)
def demo_state() -> dict[str, object]:
    tables = as_tables(build_demo_dataset())
    features = build_lot_features(tables)
    scored = score_lots(features)
    trained = train_demo_model(features)
    return {"tables": tables, "features": features, "scored": scored, "trained": trained}


def main() -> None:
    st.title("RecallShield AI")
    st.caption("Snowflake ML early-warning system for healthcare manufacturing recall risk.")

    mode = st.sidebar.radio("Mode", ["Demo", "Snowflake"], horizontal=True)
    if mode == "Snowflake":
        try:
            scored = load_snowflake_watchlist()
            scored.columns = [c.lower() for c in scored.columns]
            state = demo_state()
            tables = state["tables"]
            trained = {}
        except (SnowflakeUnavailable, Exception) as exc:
            st.warning(f"Showing demo data. Snowflake mode is not ready yet: {exc}")
            state = demo_state()
            scored = state["scored"]
            tables = state["tables"]
            trained = state["trained"]
    else:
        state = demo_state()
        scored = state["scored"]
        tables = state["tables"]
        trained = state["trained"]

    watchlist, investigation, model_tab, impact_tab = st.tabs(
        ["Recall Risk Watchlist", "Lot Investigation", "Model Performance", "Regulatory Impact"]
    )
    with watchlist:
        render_watchlist(scored)
    with investigation:
        render_investigation(scored, tables)
    with model_tab:
        render_model(scored, trained)
    with impact_tab:
        render_impact(scored)


def render_watchlist(scored: pd.DataFrame) -> None:
    impact = business_impact(scored)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Watchlist Lots", f"{impact['watchlist_lots']:,}")
    c2.metric("Recall Risk Lots", f"{impact['recall_risk_lots']:,}")
    c3.metric("Units Exposed", f"{impact['units_exposed']:,}")
    c4.metric("Est. Cost Avoided", f"${impact['estimated_recall_cost_avoided']:,.0f}")

    left, mid, right = st.columns(3)
    risk_filter = left.multiselect(
        "Risk", ["RECALL_RISK", "WATCHLIST", "LOW_RECALL_RISK"], default=["RECALL_RISK", "WATCHLIST"]
    )
    product_filter = mid.multiselect("Product", sorted(scored["product_family"].unique()))
    min_units = right.slider("Minimum shipped units", 0, int(scored["units_shipped"].max()), 0, step=1000)
    view = scored[scored["predicted_recall_risk"].isin(risk_filter)]
    if product_filter:
        view = view[view["product_family"].isin(product_filter)]
    view = view[view["units_shipped"] >= min_units].sort_values(["recall_risk_probability", "units_shipped"], ascending=False)

    st.dataframe(
        view[
            [
                "lot_id",
                "product_family",
                "supplier_name",
                "units_shipped",
                "predicted_recall_risk",
                "recall_risk_probability",
                "recommended_action",
                "top_risk_drivers",
            ]
        ],
        use_container_width=True,

    )


def render_investigation(scored: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> None:
    ordered = scored.sort_values(["recall_risk_probability", "units_shipped"], ascending=False)
    selected = st.selectbox("Lot", ordered["lot_id"].tolist())
    row = ordered[ordered["lot_id"] == selected].iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Risk", row["predicted_recall_risk"])
    c2.metric("Probability", f"{row['recall_risk_probability']:.0%}")
    c3.metric("Units Shipped", f"{int(row['units_shipped']):,}")
    c4.metric("Action", row["recommended_action"])

    st.subheader("AI Quality Investigation Brief")
    st.write(generate_quality_brief(row))

    details, evidence = st.columns([1, 1])
    with details:
        st.subheader("Top Drivers")
        st.info(row["top_risk_drivers"])
        st.json(
            {
                "product_family": row["product_family"],
                "supplier": row["supplier_name"],
                "material_lot": row["material_lot_id"],
                "temperature_excursion_minutes": int(row["temperature_excursion_minutes"]),
                "package_leak_test_failures": int(row["package_leak_test_failures"]),
                "complaint_count_90d": int(row["complaint_count_90d"]),
                "cortex_risk_signal_score": int(row["cortex_risk_signal_score"]),
            }
        )
    with evidence:
        st.subheader("Cortex Evidence")
        evidence_rows = evidence_for_lot(tables, row)
        st.dataframe(evidence_rows[["source_type", "text", "score"]], use_container_width=True)

    st.subheader("QA Decision")
    st.radio("Decision", ["MONITOR", "EXPANDED_SAMPLING", "QUARANTINE_AND_QA_REVIEW", "FIELD_ACTION_REVIEW"], horizontal=True)
    st.text_area("QA notes", placeholder="Capture investigation rationale, containment actions, and reviewer comments.")


def render_model(scored: pd.DataFrame, trained: dict[str, object]) -> None:
    metrics = model_metrics(scored)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Accuracy", f"{metrics['accuracy']:.0%}")
    c2.metric("Recall Risk Precision", f"{metrics['recall_risk_precision']:.0%}")
    c3.metric("Recall Risk Recall", f"{metrics['recall_risk_recall']:.0%}")
    c4.metric("False Negative Rate", f"{metrics['false_negative_rate']:.0%}")
    left, right = st.columns(2)
    with left:
        st.subheader("Confusion Matrix")
        st.dataframe(confusion_matrix_frame(scored), use_container_width=True)
    with right:
        st.subheader("Training Snapshot")
        st.json(trained)


def render_impact(scored: pd.DataFrame) -> None:
    by_product = (
        scored.groupby("product_family", as_index=False)
        .agg(units_exposed=("units_shipped", "sum"), recall_risk_lots=("predicted_recall_risk", lambda s: int((s == "RECALL_RISK").sum())))
        .sort_values("units_exposed", ascending=False)
    )
    st.plotly_chart(px.bar(by_product, x="product_family", y="units_exposed", color="recall_risk_lots"), use_container_width=True)

    supplier = (
        scored.groupby("supplier_name", as_index=False)
        .agg(
            lots=("lot_id", "count"),
            avg_risk=("recall_risk_probability", "mean"),
            recall_risk_lots=("predicted_recall_risk", lambda s: int((s == "RECALL_RISK").sum())),
        )
        .sort_values(["recall_risk_lots", "avg_risk"], ascending=False)
        .head(12)
    )
    st.subheader("Supplier Quality Watchlist")
    st.dataframe(supplier, use_container_width=True)


def generate_quality_brief(row: pd.Series) -> str:
    return (
        f"Lot {row['lot_id']} is predicted as {row['predicted_recall_risk']} with "
        f"{row['recall_risk_probability']:.0%} probability. The primary drivers are {row['top_risk_drivers']}. "
        f"Recommended action: {row['recommended_action']}. This is a QA decision-support draft and requires human review."
    )


if __name__ == "__main__":
    main()
