"""Turn one error per series and method into one number per method.

``errors`` is an (n_series, n_methods) array of a metric, lower being better. The
rules differ in what a single series can do to the total, and so they can crown
different methods.

Every rule uses the same series for every method: the rows in which each method
has a finite error. A rule that left out different series for different methods
would be comparing different things. ``summarise`` also says how many rows it
used, because a rule that is undefined on half the series is worth knowing about.

``widgets/metrics.js`` has the same rules; ``tests/test_widgets.py`` compares them.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

from .seeds import mulberry32


def complete(errors: np.ndarray, positive: bool = False) -> np.ndarray:
    """Mark the rows in which every method has a finite (and positive) error."""
    errors = np.asarray(errors, float)
    keep = np.isfinite(errors).all(axis=1)
    if positive:
        keep &= (np.where(np.isfinite(errors), errors, 1.0) > 0).all(axis=1)
    return keep


def mean(errors: np.ndarray) -> np.ndarray:
    """Plain average over series. A series with large numbers dominates it."""
    errors = np.asarray(errors, float)
    return errors[complete(errors)].mean(axis=0)


def median(errors: np.ndarray) -> np.ndarray:
    """Median over series. Half the series could get worse without a change."""
    errors = np.asarray(errors, float)
    return np.median(errors[complete(errors)], axis=0)


def relative(errors: np.ndarray, baseline: int) -> np.ndarray:
    """Divide every series' errors by the baseline method's error on that series."""
    errors = np.asarray(errors, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return errors / errors[:, [baseline]]


def geometric_mean_relative(errors: np.ndarray, baseline: int) -> np.ndarray:
    """Geometric mean of the errors relative to a baseline method.

    Halving the error on one series and doubling it on another cancel out, which
    the arithmetic mean of ratios does not grant. A series on which any method
    has an error of zero has no finite log ratio, and is left out for all.
    """
    errors = np.asarray(errors, float)
    rows = errors[complete(errors, positive=True)]
    return np.exp(np.log(rows / rows[:, [baseline]]).mean(axis=0))


def mean_rank(errors: np.ndarray) -> np.ndarray:
    """Average rank of each method over series: 1 is best, ties share a rank."""
    errors = np.asarray(errors, float)
    rows = errors[complete(errors)]
    return stats.rankdata(rows, axis=1, method="average").mean(axis=0)


def share_best(errors: np.ndarray) -> np.ndarray:
    """Share of series on which each method has the lowest error (ties split)."""
    errors = np.asarray(errors, float)
    rows = errors[complete(errors)]
    best = rows == rows.min(axis=1, keepdims=True)
    return np.mean(best / best.sum(axis=1, keepdims=True), axis=0)


# Rule -> (function of the table and the baseline, whether higher is better).
RULES = {
    "mean": (lambda errors, baseline: mean(errors), False),
    "median": (lambda errors, baseline: median(errors), False),
    "gmean": (geometric_mean_relative, False),
    "rank": (lambda errors, baseline: mean_rank(errors), False),
    "best": (lambda errors, baseline: share_best(errors), True),
}


def first(values: np.ndarray, higher: bool) -> int:
    """The method a rule puts first. A tie goes to the method listed first."""
    values = np.asarray(values, float)
    return int(np.argmax(values) if higher else np.argmin(values))


def summarise(errors: np.ndarray, rule: str, baseline: int = 0) -> dict:
    """One number per method under a rule, the order it gives, and the rows used.

    Returns:
        ``values``: the number of each method. ``order``: method indices from best
        to worst. ``used``: how many series the rule could use.
    """
    errors = np.asarray(errors, float)
    function, higher = RULES[rule]
    values = function(errors, baseline)
    used = int(complete(errors, positive=rule == "gmean").sum())
    order = np.argsort(-values if higher else values, kind="stable")
    return {"values": values, "order": [int(i) for i in order], "used": used}


def bootstrap(
    errors: np.ndarray, rule: str, baseline: int = 0, draws: int = 1000, seed: int = 1
) -> dict:
    """The bootstrap over series: how firm is the rule's verdict?

    A collection is a sample of the series one cares about. Each bootstrap sample
    takes as many series as there are, with repeats, and the rule is applied again.

    Returns:
        ``first``: for each method, the share of samples in which the rule put it
        first. ``low`` and ``high``: the 5% and 95% points of each method's number
        over the samples.
    """
    errors = np.asarray(errors, float)
    function, higher = RULES[rule]
    rows = errors[complete(errors, positive=rule == "gmean")]
    n, methods = rows.shape
    draw = mulberry32(seed)
    wins = np.zeros(methods)
    values = np.empty((draws, methods))
    for b in range(draws):
        picked = rows[[int(draw() * n) for _ in range(n)]]
        values[b] = function(picked, baseline)
        wins[first(values[b], higher)] += 1
    ordered = np.sort(values, axis=0)
    return {
        "first": wins / draws,
        # The same positions as the widget reads: no interpolation between draws.
        "low": ordered[int(np.floor(0.05 * (draws - 1)))],
        "high": ordered[int(np.ceil(0.95 * (draws - 1)))],
    }


def top_share(errors: np.ndarray, count: int) -> float:
    """The share of a summed error that its ``count`` largest entries carry."""
    errors = np.sort(np.asarray(errors, float))[::-1]
    return float(errors[:count].sum() / errors.sum())
