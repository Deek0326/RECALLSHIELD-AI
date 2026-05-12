from __future__ import annotations

import math
from typing import Any

import pandas as pd

from recallshield.features import categorical_feature_columns, numeric_feature_columns


RISK_LABELS = ["LOW_RECALL_RISK", "WATCHLIST", "RECALL_RISK"]


def score_lots(features: pd.DataFrame) -> pd.DataFrame:
    scored = features.copy()
    scored["risk_score_points"] = scored.apply(_risk_points, axis=1)
    scored["recall_risk_probability"] = scored["risk_score_points"].apply(
        lambda value: round(1 / (1 + math.exp(-(value - 62) / 13)), 4)
    )
    scored["predicted_recall_risk"] = scored["recall_risk_probability"].apply(_label_from_probability)
    scored["top_risk_drivers"] = scored.apply(top_risk_drivers, axis=1)
    scored["recommended_action"] = scored["predicted_recall_risk"].map(
        {
            "LOW_RECALL_RISK": "MONITOR",
            "WATCHLIST": "EXPANDED_SAMPLING",
            "RECALL_RISK": "QUARANTINE_AND_QA_REVIEW",
        }
    )
    return scored


def train_demo_model(features: pd.DataFrame) -> dict[str, Any]:
    try:
        from sklearn.compose import ColumnTransformer
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.metrics import accuracy_score, precision_recall_fscore_support
        from sklearn.model_selection import train_test_split
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import OneHotEncoder
    except Exception:
        scored = score_lots(features)
        return {"model_type": "rule_fallback", "accuracy": float((scored["recall_risk_label"] == scored["predicted_recall_risk"]).mean())}

    X = features[numeric_feature_columns() + categorical_feature_columns()]
    y = features["recall_risk_label"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.28, random_state=42, stratify=y)
    pipeline = Pipeline(
        [
            (
                "prep",
                ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), categorical_feature_columns())], remainder="passthrough"),
            ),
            ("model", RandomForestClassifier(n_estimators=160, random_state=42, class_weight="balanced")),
        ]
    )
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)
    precision, recall, f1, _ = precision_recall_fscore_support(y_test, predictions, labels=RISK_LABELS, zero_division=0)
    return {
        "model_type": "RandomForestClassifier",
        "accuracy": round(float(accuracy_score(y_test, predictions)), 4),
        "precision_by_label": dict(zip(RISK_LABELS, [round(float(v), 4) for v in precision])),
        "recall_by_label": dict(zip(RISK_LABELS, [round(float(v), 4) for v in recall])),
        "f1_by_label": dict(zip(RISK_LABELS, [round(float(v), 4) for v in f1])),
        "training_rows": int(len(features)),
    }


def top_risk_drivers(row: pd.Series, limit: int = 5) -> str:
    drivers: list[tuple[int, str]] = []
    if row["supplier_defect_rate_180d"] >= 0.055:
        drivers.append((22, f"supplier defect rate {row['supplier_defect_rate_180d']:.1%}"))
    if row["material_lot_prior_nc_count"] >= 2:
        drivers.append((20, f"{int(row['material_lot_prior_nc_count'])} prior material-lot nonconformances"))
    if row["temperature_excursion_minutes"] >= 45:
        drivers.append((18, f"{int(row['temperature_excursion_minutes'])} temperature excursion minutes"))
    if row["package_leak_test_failures"] >= 2:
        drivers.append((24, f"{int(row['package_leak_test_failures'])} package leak test failures"))
    if row["cortex_risk_signal_score"] >= 45:
        drivers.append((23, "Cortex text signals show repeated quality concerns"))
    if row["patient_safety_mentions"] > 0:
        drivers.append((25, "patient-safety language in quality documents"))
    if row["distribution_region_count"] >= 7:
        drivers.append((10, "broad distribution exposure"))
    drivers = sorted(drivers, reverse=True)
    return "; ".join(description for _, description in drivers[:limit]) or "no major recall risk drivers"


def _risk_points(row: pd.Series) -> int:
    score = 5
    score += 24 if row["supplier_defect_rate_180d"] >= 0.055 else 0
    score += max(0, 90 - row["supplier_audit_score"]) // 2
    score += row["material_lot_prior_nc_count"] * 8
    score += min(18, row["line_downtime_minutes"] // 12)
    score += min(14, row["line_changeover_count"] * 4)
    score += 20 if row["sterility_test_margin"] <= 0.08 else 0
    score += min(16, row["bioburden_count"] // 12)
    score += min(20, int(row["seal_strength_stddev"] * 1.6))
    score += row["package_leak_test_failures"] * 7
    score += row["inspection_failure_count"] * 5
    score += min(20, row["temperature_excursion_minutes"] // 12)
    score += min(16, row["humidity_excursion_minutes"] // 14)
    score += row["deviation_count_30d"] * 5
    score += row["open_capa_count"] * 7
    score += min(24, row["cortex_risk_signal_score"] // 4)
    score += 8 if row["distribution_region_count"] >= 7 else 0
    return int(min(score, 100))


def _label_from_probability(probability: float) -> str:
    if probability >= 0.74:
        return "RECALL_RISK"
    if probability >= 0.38:
        return "WATCHLIST"
    return "LOW_RECALL_RISK"
