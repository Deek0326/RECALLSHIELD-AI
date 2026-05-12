from __future__ import annotations

import pandas as pd


def model_metrics(scored: pd.DataFrame) -> dict[str, float]:
    actual = scored["recall_risk_label"]
    predicted = scored["predicted_recall_risk"]
    high_actual = actual == "RECALL_RISK"
    high_predicted = predicted == "RECALL_RISK"
    tp = int((high_actual & high_predicted).sum())
    fp = int((~high_actual & high_predicted).sum())
    fn = int((high_actual & ~high_predicted).sum())
    tn = int((~high_actual & ~high_predicted).sum())
    return {
        "accuracy": round(float((actual == predicted).mean()), 4),
        "recall_risk_precision": round(_safe_div(tp, tp + fp), 4),
        "recall_risk_recall": round(_safe_div(tp, tp + fn), 4),
        "false_positive_rate": round(_safe_div(fp, fp + tn), 4),
        "false_negative_rate": round(_safe_div(fn, fn + tp), 4),
    }


def confusion_matrix_frame(scored: pd.DataFrame) -> pd.DataFrame:
    labels = ["LOW_RECALL_RISK", "WATCHLIST", "RECALL_RISK"]
    return pd.crosstab(scored["recall_risk_label"], scored["predicted_recall_risk"], rownames=["actual"], colnames=["predicted"]).reindex(
        index=labels, columns=labels, fill_value=0
    )


def business_impact(scored: pd.DataFrame) -> dict[str, float]:
    risk = scored[scored["predicted_recall_risk"] == "RECALL_RISK"]
    exposed_units = float(risk["units_shipped"].sum())
    estimated_cost = exposed_units * 3.75
    return {
        "watchlist_lots": int((scored["predicted_recall_risk"] != "LOW_RECALL_RISK").sum()),
        "recall_risk_lots": int(len(risk)),
        "units_exposed": int(exposed_units),
        "estimated_recall_cost_avoided": round(estimated_cost, 2),
    }


def _safe_div(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0
