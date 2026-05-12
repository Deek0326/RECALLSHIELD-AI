from recallshield.demo_data import as_tables, build_demo_dataset
from recallshield.evaluation import business_impact, model_metrics
from recallshield.features import build_lot_features
from recallshield.model import score_lots
from recallshield.search import evidence_for_lot
from recallshield.signals import build_quality_corpus, structured_signal_json


def test_evidence_search_and_signal_extraction():
    tables = as_tables(build_demo_dataset(seed=53))
    scored = score_lots(build_lot_features(tables))
    row = scored.sort_values("recall_risk_probability", ascending=False).iloc[0]

    evidence = evidence_for_lot(tables, row)
    signal = structured_signal_json(evidence.iloc[0]["text"])

    assert not evidence.empty
    assert "defect_type" in signal
    assert signal["recommended_routing"] in {"QA_REVIEW", "MONITOR"}


def test_metrics_are_bounded():
    scored = score_lots(build_lot_features(as_tables(build_demo_dataset(seed=59))))
    metrics = model_metrics(scored)
    impact = business_impact(scored)

    assert 0 <= metrics["accuracy"] <= 1
    assert 0 <= metrics["recall_risk_precision"] <= 1
    assert impact["watchlist_lots"] >= impact["recall_risk_lots"]
