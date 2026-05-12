from recallshield.demo_data import as_tables, build_demo_dataset
from recallshield.features import build_lot_features
from recallshield.model import score_lots


def test_model_scores_lots_with_expected_fields():
    features = build_lot_features(as_tables(build_demo_dataset(seed=43)))
    scored = score_lots(features)

    assert "predicted_recall_risk" in scored.columns
    assert "recall_risk_probability" in scored.columns
    assert "top_risk_drivers" in scored.columns
    assert scored["recall_risk_probability"].between(0, 1).all()


def test_high_risk_signals_raise_probability():
    features = build_lot_features(as_tables(build_demo_dataset(seed=47)))
    scored = score_lots(features)

    high_signal = scored[scored["cortex_risk_signal_score"] >= 45]
    low_signal = scored[scored["cortex_risk_signal_score"] < 45]

    assert not high_signal.empty
    assert high_signal["recall_risk_probability"].mean() > low_signal["recall_risk_probability"].mean()
