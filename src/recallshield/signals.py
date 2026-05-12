from __future__ import annotations

import re

import pandas as pd


SIGNAL_KEYWORDS = {
    "seal_failure_mentions": ["seal", "leak", "leakage", "sterile barrier"],
    "sterility_mentions": ["sterility", "bioburden", "sterile"],
    "contamination_mentions": ["particulate", "contamination", "foreign material"],
    "supplier_issue_mentions": ["supplier", "nonconformance", "material lot"],
    "temperature_mentions": ["temperature", "validated range", "excursion"],
    "patient_safety_mentions": ["patient safety", "field failure", "serious"],
}


def extract_text_signals(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    corpus = build_quality_corpus(tables)
    rows = []
    for lot_id, group in corpus.groupby("lot_id"):
        text = " ".join(group["text"].fillna("").str.lower())
        row = {"lot_id": lot_id, "quality_document_count": int(len(group))}
        for signal, keywords in SIGNAL_KEYWORDS.items():
            row[signal] = sum(text.count(keyword) for keyword in keywords)
        row["complaint_severity_score"] = _severity_score(tables["complaints"], lot_id)
        row["cortex_risk_signal_score"] = min(
            100,
            row["seal_failure_mentions"] * 12
            + row["sterility_mentions"] * 10
            + row["contamination_mentions"] * 9
            + row["supplier_issue_mentions"] * 7
            + row["temperature_mentions"] * 7
            + row["patient_safety_mentions"] * 15
            + row["complaint_severity_score"] * 6,
        )
        rows.append(row)
    return pd.DataFrame(rows)


def build_quality_corpus(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    complaints = tables["complaints"].rename(
        columns={"complaint_id": "source_id", "complaint_text": "text", "complaint_date": "created_at"}
    )
    complaints["source_type"] = "complaint"

    deviations = tables["deviations"].rename(
        columns={"deviation_id": "source_id", "deviation_text": "text", "opened_date": "created_at"}
    )
    deviations["source_type"] = "deviation"

    capa = tables["capa_records"].rename(columns={"capa_id": "source_id", "capa_text": "text", "opened_date": "created_at"})
    capa["source_type"] = "capa"

    return pd.concat(
        [
            complaints[["source_id", "source_type", "lot_id", "text", "created_at"]],
            deviations[["source_id", "source_type", "lot_id", "text", "created_at"]],
            capa[["source_id", "source_type", "lot_id", "text", "created_at"]],
        ],
        ignore_index=True,
    )


def structured_signal_json(text: str) -> dict[str, object]:
    lowered = text.lower()
    defect_type = "general_quality"
    if re.search(r"seal|leak|barrier", lowered):
        defect_type = "packaging_seal_failure"
    elif re.search(r"sterility|bioburden", lowered):
        defect_type = "sterility_concern"
    elif re.search(r"particulate|contamination", lowered):
        defect_type = "contamination_concern"
    elif re.search(r"supplier|material lot", lowered):
        defect_type = "supplier_quality"
    return {
        "defect_type": defect_type,
        "severity": "high" if re.search(r"patient safety|serious|repeated|field failure", lowered) else "medium",
        "patient_safety_signal": bool(re.search(r"patient safety|serious|field failure", lowered)),
        "recommended_routing": "QA_REVIEW" if defect_type != "general_quality" else "MONITOR",
    }


def _severity_score(complaints: pd.DataFrame, lot_id: str) -> int:
    values = {"low": 1, "medium": 2, "high": 4, "critical": 6}
    lot_complaints = complaints[complaints["lot_id"] == lot_id]
    return int(lot_complaints["severity"].map(values).sum())
