"""Forecast metrics, each written as its definition.

Arguments are NumPy arrays of one shape: ``y`` holds what happened and ``f`` the
forecasts. Every function returns the average over all entries unless it says
otherwise, so a caller who wants one number per horizon passes one horizon at a time
(or uses the ``*_each`` function and averages along an axis).

Lower is better for every score here. Coverage and the PIT are not scores: they are
compared with a target.
"""

from __future__ import annotations

import numpy as np
from scipy import special, stats

# ------------------------------------------------------------ point forecasts


def mae(y: np.ndarray, f: np.ndarray) -> float:
    """Mean absolute error: mean |y - f|. The median minimises it."""
    return float(np.mean(np.abs(np.asarray(y) - np.asarray(f))))


def mse(y: np.ndarray, f: np.ndarray) -> float:
    """Mean squared error: mean (y - f)^2. The mean minimises it."""
    return float(np.mean((np.asarray(y) - np.asarray(f)) ** 2))


def rmse(y: np.ndarray, f: np.ndarray) -> float:
    """Root mean squared error, in the units of y."""
    return float(np.sqrt(mse(y, f)))


def mape(y: np.ndarray, f: np.ndarray) -> float:
    """Mean absolute percentage error: 100 * mean |y - f| / |y|.

    Infinite when some y is 0 and its forecast is not. An entry with y = f = 0
    counts as no error.
    """
    y, f = np.asarray(y, float), np.asarray(f, float)
    gap = np.abs(y - f)
    with np.errstate(divide="ignore", invalid="ignore"):
        each = np.where(gap == 0, 0.0, gap / np.abs(y))
    return float(100 * np.mean(each))


def smape(y: np.ndarray, f: np.ndarray) -> float:
    """Symmetric MAPE, as in the M4 competition: 200 * mean |y - f| / (|y| + |f|).

    It lies between 0 and 200. An entry with y = f = 0 counts as no error.
    """
    y, f = np.asarray(y, float), np.asarray(f, float)
    gap = np.abs(y - f)
    with np.errstate(divide="ignore", invalid="ignore"):
        each = np.where(gap == 0, 0.0, gap / (np.abs(y) + np.abs(f)))
    return float(200 * np.mean(each))


def naive_scale(train: np.ndarray, period: int = 1, power: int = 1) -> float:
    """In-sample error of the seasonal naive forecast, one step ahead.

    For ``power=1`` this is the mean of |y[t] - y[t-m]| over the training series,
    the denominator of MASE. For ``power=2`` it is the root of the mean of
    (y[t] - y[t-m])^2, the denominator of RMSSE. NaN when the series is not longer
    than the period.
    """
    train = np.asarray(train, float)
    if len(train) <= period:
        return float("nan")
    steps = np.abs(train[period:] - train[:-period])
    if power == 1:
        return float(np.mean(steps))
    return float(np.sqrt(np.mean(steps**2)))


def mase(y: np.ndarray, f: np.ndarray, train: np.ndarray, period: int = 1) -> float:
    """Mean absolute scaled error: MAE divided by ``naive_scale(train, period)``."""
    return mae(y, f) / naive_scale(train, period, 1)


def rmsse(y: np.ndarray, f: np.ndarray, train: np.ndarray, period: int = 1) -> float:
    """Root mean squared scaled error: RMSE over ``naive_scale(train, period, 2)``."""
    return rmse(y, f) / naive_scale(train, period, 2)


# ------------------------------------------------------- quantiles, intervals


def pinball_each(y: np.ndarray, q: np.ndarray, tau: float | np.ndarray) -> np.ndarray:
    """Pinball loss of each forecast: (y - q) * (tau - 1[y < q])."""
    y, q = np.asarray(y, float), np.asarray(q, float)
    return (y - q) * (tau - (y < q))


def pinball(y: np.ndarray, q: np.ndarray, tau: float | np.ndarray) -> float:
    """Mean pinball loss of a forecast of the tau-quantile.

    Costs tau per unit when the outcome is above the forecast and 1 - tau per unit
    when it is below. At tau = 0.5 it is half the MAE.
    """
    return float(np.mean(pinball_each(y, q, tau)))


def coverage(y: np.ndarray, lower: np.ndarray, upper: np.ndarray) -> float:
    """Share of outcomes inside their interval, ends included."""
    y = np.asarray(y, float)
    return float(np.mean((y >= lower) & (y <= upper)))


def width(lower: np.ndarray, upper: np.ndarray) -> float:
    """Mean width of the intervals: the sharpness of the forecast."""
    return float(np.mean(np.asarray(upper, float) - np.asarray(lower, float)))


def interval_score(
    y: np.ndarray, lower: np.ndarray, upper: np.ndarray, alpha: float
) -> float:
    """Interval (Winkler) score of a central 1 - alpha interval.

    The width, plus 2 / alpha times the distance by which an outcome misses the
    interval. It equals 2 / alpha times the sum of the two pinball losses of its
    ends, at tau = alpha / 2 and 1 - alpha / 2.
    """
    y, lower, upper = (np.asarray(a, float) for a in (y, lower, upper))
    below = np.maximum(lower - y, 0.0)
    above = np.maximum(y - upper, 0.0)
    return float(np.mean(upper - lower + 2 / alpha * (below + above)))


def interval_score_each(
    y: np.ndarray, lower: np.ndarray, upper: np.ndarray, alpha: float
) -> np.ndarray:
    """Interval score of each outcome. ``interval_score`` is its mean."""
    y, lower, upper = (np.asarray(a, float) for a in (y, lower, upper))
    below = np.maximum(lower - y, 0.0)
    above = np.maximum(y - upper, 0.0)
    return upper - lower + 2 / alpha * (below + above)


# ------------------------------------------------------ whole distributions


def crps_gaussian_each(y: np.ndarray, mean: np.ndarray, sd: np.ndarray) -> np.ndarray:
    """CRPS of a normal forecast, entry by entry (Gneiting and Raftery 2007).

    sd * [ z (2 Phi(z) - 1) + 2 phi(z) - 1 / sqrt(pi) ],  z = (y - mean) / sd.
    """
    y, mean, sd = (np.asarray(a, float) for a in (y, mean, sd))
    z = (y - mean) / sd
    return sd * (
        z * (2 * stats.norm.cdf(z) - 1) + 2 * stats.norm.pdf(z) - 1 / np.sqrt(np.pi)
    )


def crps_gaussian(y: np.ndarray, mean: np.ndarray, sd: np.ndarray) -> float:
    """Mean CRPS of normal forecasts, in the units of y."""
    return float(np.mean(crps_gaussian_each(y, mean, sd)))


def crps_samples_each(y: np.ndarray, samples: np.ndarray) -> np.ndarray:
    """CRPS of an ensemble: E|X - y| - E|X - X'| / 2, entry by entry.

    ``samples`` has one more axis than ``y``, the last, which holds the members.
    X and X' are two independent draws from the members. The second term uses the
    sorted members, so the cost is O(k log k) for k members, not O(k^2).
    """
    y = np.asarray(y, float)
    x = np.sort(np.asarray(samples, float), axis=-1)
    k = x.shape[-1]
    first = np.mean(np.abs(x - y[..., None]), axis=-1)
    # sum over i, j of |x_i - x_j| = 2 * sum over i of (2i - k + 1) x_(i), i = 0..k-1
    weights = 2 * np.arange(k) - k + 1
    second = np.sum(weights * x, axis=-1) / k**2
    return first - second


def crps_samples(y: np.ndarray, samples: np.ndarray) -> float:
    """Mean CRPS of ensemble forecasts."""
    return float(np.mean(crps_samples_each(y, samples)))


def crps_quantiles(y: np.ndarray, q: np.ndarray, taus: np.ndarray) -> float:
    """CRPS from a set of quantile forecasts: twice the pinball loss, averaged.

    CRPS is the integral of 2 * pinball over tau in (0, 1). With the quantiles at
    ``taus`` (last axis of ``q``) the integral becomes a sum, by the trapezoid
    rule on the taus, so it is only as good as the grid.
    """
    y, q, taus = np.asarray(y, float), np.asarray(q, float), np.asarray(taus, float)
    losses = pinball_each(y[..., None], q, taus)
    return float(np.mean(2 * np.trapezoid(losses, taus, axis=-1)))


def log_score_gaussian_each(
    y: np.ndarray, mean: np.ndarray, sd: np.ndarray
) -> np.ndarray:
    """Negative log density of a normal forecast at the outcome, in nats."""
    y, mean, sd = (np.asarray(a, float) for a in (y, mean, sd))
    return 0.5 * np.log(2 * np.pi * sd**2) + (y - mean) ** 2 / (2 * sd**2)


def log_score_gaussian(y: np.ndarray, mean: np.ndarray, sd: np.ndarray) -> float:
    """Mean negative log likelihood of normal forecasts, in nats."""
    return float(np.mean(log_score_gaussian_each(y, mean, sd)))


def pit_gaussian(y: np.ndarray, mean: np.ndarray, sd: np.ndarray) -> np.ndarray:
    """Probability integral transform of a normal forecast: Phi((y - mean) / sd).

    Uniform on (0, 1) when the forecasts are the true distributions.
    """
    y, mean, sd = (np.asarray(a, float) for a in (y, mean, sd))
    return stats.norm.cdf((y - mean) / sd)


def pit_samples(y: np.ndarray, samples: np.ndarray, u: np.ndarray) -> np.ndarray:
    """PIT of an ensemble: the share of members below y, ties broken at random.

    ``u`` holds uniform random numbers of the shape of ``y``. They spread an
    outcome that ties with some members evenly over its ranks, which keeps the PIT
    uniform for counts and other discrete outcomes.
    """
    y, x = np.asarray(y, float), np.asarray(samples, float)
    below = np.mean(x < y[..., None], axis=-1)
    equal = np.mean(x == y[..., None], axis=-1)
    return below + np.asarray(u, float) * equal


def pit_poisson(y: np.ndarray, rate: np.ndarray, u: np.ndarray) -> np.ndarray:
    """Randomised PIT of a Poisson forecast: F(y - 1) + u * P(Y = y)."""
    y = np.asarray(y, float)
    return stats.poisson.cdf(y - 1, rate) + np.asarray(u, float) * stats.poisson.pmf(
        y, rate
    )


def pit_histogram(pit: np.ndarray, bins: int = 10) -> np.ndarray:
    """Share of PIT values in each of ``bins`` equal bins. Flat means calibrated.

    Bin k holds k / bins <= u < (k + 1) / bins, and the last bin holds u = 1 too.
    The bin of u is floor(u * bins), the same line as in ``widgets/metrics.js``.
    A PIT that is a share of 10,000 draws lands on an edge often, and
    ``numpy.histogram`` goes by edges held as floats: it puts 0.3 below the edge
    0.30000000000000004, in the bin that ends at 0.3.
    """
    pit = np.asarray(pit, float)
    if pit.size == 0 or not (pit.min() >= 0 and pit.max() <= 1):
        raise ValueError("a PIT histogram needs values between 0 and 1")
    at = np.minimum(bins - 1, np.floor(pit * bins).astype(int))
    return np.bincount(at, minlength=bins) / pit.size


def pit_gap(pit: np.ndarray) -> np.ndarray:
    """How far PIT values are from uniform: the Kolmogorov-Smirnov distance.

    The largest gap, over u in [0, 1], between the share of values at or below u
    and u itself. It is 0 for a perfectly even spread and at most 1. Taken along
    the last axis, so a table of PIT values gives one distance a row.
    """
    u = np.sort(np.asarray(pit, float), axis=-1)
    n = u.shape[-1]
    steps = np.arange(1, n + 1) / n
    return np.maximum(np.max(steps - u, axis=-1), np.max(u - (steps - 1 / n), axis=-1))


def gaussian_quantile(mean: np.ndarray, sd: np.ndarray, tau: float) -> np.ndarray:
    """The tau-quantile of a normal forecast: mean + sd * Phi^-1(tau)."""
    return np.asarray(mean, float) + np.asarray(sd, float) * special.ndtri(tau)


def gaussian_interval(
    mean: np.ndarray, sd: np.ndarray, level: float
) -> tuple[np.ndarray, np.ndarray]:
    """The central interval of a normal forecast that should hold ``level`` of outcomes."""
    half = special.ndtri(0.5 + level / 2) * np.asarray(sd, float)
    return np.asarray(mean, float) - half, np.asarray(mean, float) + half


# ---------------------------------------------------------------- dispatch

POINT = {"MAE": mae, "RMSE": rmse, "MAPE": mape, "sMAPE": smape}
