"""Turn one error per series and method into one number per method.

``errors`` is an (n_series, n_methods) array of a metric, lower being better. The
rules differ in what a single series can do to the total, and so they can crown
different methods.
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def mean(errors: np.ndarray) -> np.ndarray:
    """Plain average over series. A series with large numbers dominates it."""
    return np.nanmean(errors, axis=0)


def median(errors: np.ndarray) -> np.ndarray:
    """Median over series. Half the series could get worse without a change."""
    return np.nanmedian(errors, axis=0)


def relative(errors: np.ndarray, baseline: int) -> np.ndarray:
    """Divide every series' errors by the baseline method's error on that series."""
    errors = np.asarray(errors, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return errors / errors[:, [baseline]]


def geometric_mean_relative(errors: np.ndarray, baseline: int) -> np.ndarray:
    """Geometric mean of the errors relative to a baseline method.

    Halving the error on one series and doubling it on another cancel out, which
    the arithmetic mean of ratios does not grant. Series where a ratio is zero,
    infinite or undefined are left out of that method's mean.
    """
    ratio = relative(errors, baseline)
    with np.errstate(divide="ignore", invalid="ignore"):
        logs = np.log(ratio)
    logs[~np.isfinite(logs)] = np.nan
    return np.exp(np.nanmean(logs, axis=0))


def mean_rank(errors: np.ndarray) -> np.ndarray:
    """Average rank of each method over series: 1 is best, ties share a rank."""
    errors = np.asarray(errors, float)
    ranks = stats.rankdata(errors, axis=1, method="average", nan_policy="omit")
    return np.nanmean(ranks, axis=0)


def share_best(errors: np.ndarray) -> np.ndarray:
    """Share of series on which each method has the lowest error (ties split)."""
    errors = np.asarray(errors, float)
    best = errors == np.nanmin(errors, axis=1, keepdims=True)
    return np.mean(best / best.sum(axis=1, keepdims=True), axis=0)


RULES = {
    "mean": mean,
    "median": median,
    "mean rank": mean_rank,
}
