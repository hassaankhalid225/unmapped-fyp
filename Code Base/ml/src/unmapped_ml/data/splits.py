"""Leak-free dataset splits (Research/06: 70/10/20, stratified by script, frozen test).

* Grouped by `author_hash`: one author's posts never span train and test (authors
  re-use phrasing, which would inflate F1).
* Stratified by `script` so Urdu / Roman-Urdu / English / mixed keep their shares.
* Frozen: assignments are written to a manifest; ids already in it keep their split
  forever, so adding data never moves a test post into training.
* `region_holdout`: train on one region, test on the other (generalisation study).
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

SPLITS = ("train", "dev", "test")


def assign_splits(
    rows: Sequence[dict],
    *,
    seed: int = 42,
    test_folds: int = 2,
    dev_folds: int = 1,
    n_folds: int = 10,
    manifest: Path | None = None,
) -> dict[str, str]:
    """id -> split. With 10 folds: 2 test (20 %), 1 dev (10 %), 7 train (70 %)."""
    frozen: dict[str, str] = {}
    if manifest is not None and manifest.exists():
        frozen = json.loads(manifest.read_text(encoding="utf-8"))
    new = [r for r in rows if r["id"] not in frozen]
    out = dict(frozen)
    groups = [r.get("author_hash") or r["id"] for r in new]
    if new and len(set(groups)) < 2:
        # too few new authors to split by group: new data only ever joins training
        out.update({r["id"]: "train" for r in new})
        new = []
    if new:
        strata = [r.get("script", "unknown") for r in new]
        k = min(n_folds, max(2, len(set(groups))))
        if len(new) < k or len(set(strata)) > len(new) // k:
            strata = ["all"] * len(new)
        sgkf = StratifiedGroupKFold(n_splits=k, shuffle=True, random_state=seed)
        fold_of = np.zeros(len(new), dtype=int)
        for f, (_, idx) in enumerate(sgkf.split(np.zeros(len(new)), strata, groups)):
            fold_of[idx] = f
        n_test = max(1, round(k * test_folds / n_folds))
        n_dev = max(1, round(k * dev_folds / n_folds)) if k > 2 else 0
        for r, f in zip(new, fold_of, strict=True):
            out[r["id"]] = "test" if f < n_test else "dev" if f < n_test + n_dev else "train"
    if manifest is not None:
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text(json.dumps(out, indent=0, sort_keys=True), encoding="utf-8")
    return out


def region_holdout(rows: Sequence[dict], test_region: str) -> dict[str, str]:
    return {r["id"]: "test" if r.get("region") == test_region else "train" for r in rows}
