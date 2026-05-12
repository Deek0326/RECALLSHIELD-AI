from recallshield.demo_data import as_tables, build_demo_dataset
from recallshield.features import build_lot_features


def test_features_include_cortex_signals_and_target():
    features = build_lot_features(as_tables(build_demo_dataset(seed=41)))

    assert len(features) > 0
    assert "cortex_risk_signal_score" in features.columns
    assert "recall_risk_label" in features.columns
    assert features["cortex_risk_signal_score"].between(0, 100).all()
