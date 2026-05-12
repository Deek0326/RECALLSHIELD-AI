from __future__ import annotations

import re

import pandas as pd

from recallshield.signals import build_quality_corpus


def search_evidence(corpus: pd.DataFrame, query: str, lot_id: str | None = None, limit: int = 6) -> pd.DataFrame:
    candidates = corpus.copy()
    if lot_id:
        candidates = candidates[candidates["lot_id"] == lot_id]
    tokens = [token for token in re.findall(r"[a-z0-9_]+", query.lower()) if len(token) > 2]
    candidates["score"] = candidates["text"].str.lower().apply(lambda text: sum(text.count(token) for token in tokens))
    return candidates.sort_values(["score", "source_type"], ascending=[False, True]).head(limit).reset_index(drop=True)


def evidence_for_lot(tables: dict[str, pd.DataFrame], row: pd.Series, limit: int = 6) -> pd.DataFrame:
    corpus = build_quality_corpus(tables)
    query = " ".join(
        [
            str(row.get("top_risk_drivers", "")),
            "seal leak sterility concern particulate supplier nonconformance temperature excursion patient safety",
        ]
    )
    return search_evidence(corpus, query=query, lot_id=str(row["lot_id"]), limit=limit)
