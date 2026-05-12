from __future__ import annotations

import pandas as pd

from recallshield.signals import extract_text_signals


def build_lot_features(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    lots = tables["product_lots"].copy()
    material = tables["material_lots"].copy()
    suppliers = tables["suppliers"].copy()
    production = tables["production_runs"].copy()
    tests = tables["quality_tests"].copy()
    env = tables["environmental_logs"].copy()
    distribution = tables["distribution"].copy()
    events = tables["quality_events"].copy()
    text_signals = extract_text_signals(tables)

    complaint_counts = tables["complaints"].groupby("lot_id").size().rename("complaint_count_90d").reset_index()
    deviation_counts = tables["deviations"].groupby("lot_id").size().rename("deviation_count_30d").reset_index()
    capa_counts = tables["capa_records"].groupby("lot_id").size().rename("open_capa_count").reset_index()

    features = (
        lots.merge(material, on="material_lot_id", how="left")
        .merge(suppliers, on="supplier_id", how="left")
        .merge(production, on="lot_id", how="left")
        .merge(tests, on="lot_id", how="left")
        .merge(env, on="lot_id", how="left")
        .merge(distribution[["lot_id", "days_since_release"]], on="lot_id", how="left")
        .merge(complaint_counts, on="lot_id", how="left")
        .merge(deviation_counts, on="lot_id", how="left")
        .merge(capa_counts, on="lot_id", how="left")
        .merge(text_signals, on="lot_id", how="left")
        .merge(events, on="lot_id", how="left")
    )

    fill_zero = [
        "complaint_count_90d",
        "deviation_count_30d",
        "open_capa_count",
        "quality_document_count",
        "seal_failure_mentions",
        "sterility_mentions",
        "contamination_mentions",
        "supplier_issue_mentions",
        "temperature_mentions",
        "patient_safety_mentions",
        "complaint_severity_score",
        "cortex_risk_signal_score",
    ]
    for column in fill_zero:
        features[column] = features[column].fillna(0)

    return features[feature_columns(include_target=True)].sort_values("lot_id").reset_index(drop=True)


def numeric_feature_columns() -> list[str]:
    return [
        "supplier_defect_rate_180d",
        "supplier_audit_score",
        "material_lot_prior_nc_count",
        "line_downtime_minutes",
        "line_changeover_count",
        "batch_size",
        "sterility_test_margin",
        "bioburden_count",
        "seal_strength_stddev",
        "package_leak_test_failures",
        "inspection_failure_count",
        "temperature_excursion_minutes",
        "humidity_excursion_minutes",
        "units_shipped",
        "distribution_region_count",
        "days_since_release",
        "complaint_count_90d",
        "deviation_count_30d",
        "open_capa_count",
        "seal_failure_mentions",
        "sterility_mentions",
        "contamination_mentions",
        "supplier_issue_mentions",
        "temperature_mentions",
        "patient_safety_mentions",
        "complaint_severity_score",
        "cortex_risk_signal_score",
    ]


def categorical_feature_columns() -> list[str]:
    return ["product_family", "material_type", "region", "line_id", "operator_shift"]


def feature_columns(include_target: bool = False) -> list[str]:
    columns = [
        "lot_id",
        "product_family",
        "supplier_id",
        "supplier_name",
        "material_lot_id",
        "material_type",
        "region",
        "line_id",
        "operator_shift",
        *numeric_feature_columns(),
        "event_type",
    ]
    if include_target:
        columns.append("recall_risk_label")
    return columns
