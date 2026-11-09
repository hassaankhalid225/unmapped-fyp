"""Train M4: residual (actual − OSRM) seconds per road segment. Usage: python -m unmapped_ml.travel_time.train"""

from __future__ import annotations

import json

import lightgbm as lgb
import pandas as pd
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit

from unmapped_ml.config import load_config
from unmapped_ml.paths import ROOT


def main() -> None:
    cfg = load_config("m4_travel_time")
    df = pd.read_csv(ROOT / cfg["data"])
    for c in cfg["categorical"]:
        df[c] = df[c].astype("category")
    # split by trip so segments from one trip never leak across train/test
    tr_idx, te_idx = next(GroupShuffleSplit(test_size=0.2, random_state=42).split(df, groups=df["trip_id"]))
    tr, te = df.iloc[tr_idx], df.iloc[te_idx]
    booster = lgb.train(
        dict(cfg["params"], verbose=-1),
        lgb.Dataset(tr[cfg["features"]], tr[cfg["target"]]),
        num_boost_round=cfg["num_boost_round"],
    )
    pred_total = te["osrm_s"] + booster.predict(te[cfg["features"]])
    actual = te["osrm_s"] + te[cfg["target"]]
    metrics = {
        "mae_s_model": float(mean_absolute_error(actual, pred_total)),
        "mae_s_osrm": float(mean_absolute_error(actual, te["osrm_s"])),
        "mape_model": float(((pred_total - actual).abs() / actual).mean()),
        "mape_osrm": float(((te["osrm_s"] - actual).abs() / actual).mean()),
    }
    booster.save_model(str(ROOT / cfg["output"]))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
