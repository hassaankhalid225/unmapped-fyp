"""Metrics shared by all models and the paper (Documentation/06 §6)."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np


def bootstrap_ci(
    stat: Callable[[np.ndarray], float],
    n_items: int,
    *,
    n_boot: int = 1000,
    seed: int = 0,
    alpha: float = 0.05,
) -> tuple[float, float]:
    """Percentile CI by resampling item indices (posts, spots, trips...)."""
    if n_items == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    vals = [stat(rng.integers(0, n_items, n_items)) for _ in range(n_boot)]
    return float(np.quantile(vals, alpha / 2)), float(np.quantile(vals, 1 - alpha / 2))


def expected_calibration_error(y_true: Sequence[int], prob: Sequence[float], n_bins: int = 10) -> float:
    y, p = np.asarray(y_true, dtype=float), np.asarray(prob, dtype=float)
    bins = np.clip((p * n_bins).astype(int), 0, n_bins - 1)
    ece = 0.0
    for b in range(n_bins):
        m = bins == b
        if m.any():
            ece += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(ece)


def precision_at_k(y_true: Sequence[int], score: Sequence[float], k: int) -> float:
    order = np.argsort(-np.asarray(score))[:k]
    return float(np.asarray(y_true)[order].mean()) if len(order) else float("nan")


def mape(actual: Sequence[float], pred: Sequence[float]) -> float:
    a, p = np.asarray(actual, dtype=float), np.asarray(pred, dtype=float)
    m = a > 0
    return float(np.mean(np.abs(p[m] - a[m]) / a[m]))
