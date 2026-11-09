from unmapped_ml.config import load_config
from unmapped_ml.credibility.train import synthetic, train


def test_m3_trains_on_synthetic_and_respects_monotonicity():
    cfg = load_config("m3_credibility")
    booster, metrics = train(synthetic(800), cfg)
    assert metrics["auc"] > 0.8
    df = synthetic(50, seed=1).drop(columns=["is_real"])
    low, high = df.copy(), df.copy()
    low["distinct_authors"], high["distinct_authors"] = 1, 10
    assert (booster.predict(high) >= booster.predict(low) - 1e-9).all()
