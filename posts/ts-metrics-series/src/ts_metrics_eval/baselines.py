"""The simple forecasts that every model has to beat.

Each takes the training series and returns forecasts for steps 1 to ``horizon``
after its end. None has anything to fit, so none can overfit.
"""

from __future__ import annotations

import numpy as np


def naive(train: np.ndarray, horizon: int) -> np.ndarray:
    """Repeat the last value: f[h] = y[T]."""
    return np.full(horizon, float(train[-1]))


def seasonal_naive(train: np.ndarray, horizon: int, period: int) -> np.ndarray:
    """Repeat the last season: f[h] = y[T + h - m * ceil(h / m)]."""
    train = np.asarray(train, float)
    if len(train) < period:
        return naive(train, horizon)
    last = train[-period:]
    return last[np.arange(horizon) % period]


def drift(train: np.ndarray, horizon: int) -> np.ndarray:
    """Extend the line from the first value to the last.

    f[h] = y[T] + h * (y[T] - y[1]) / (T - 1)
    """
    train = np.asarray(train, float)
    slope = (train[-1] - train[0]) / (len(train) - 1) if len(train) > 1 else 0.0
    return train[-1] + slope * np.arange(1, horizon + 1)


def rolling_mean(train: np.ndarray, horizon: int, window: int) -> np.ndarray:
    """Repeat the mean of the last ``window`` values."""
    return np.full(horizon, float(np.mean(np.asarray(train, float)[-window:])))


def mean(train: np.ndarray, horizon: int) -> np.ndarray:
    """Repeat the mean of the whole training series."""
    return np.full(horizon, float(np.mean(train)))


def zero(train: np.ndarray, horizon: int) -> np.ndarray:
    """Forecast nothing at every step."""
    return np.zeros(horizon)


# ------------------------------------------------ smoothing, with one setting to fit

# The smoothing weights that are tried. A weight of 1 is the naive forecast.
ALPHAS = np.round(np.arange(0.05, 1.0001, 0.05), 2)


def ses_level(train: np.ndarray, alpha: float) -> np.ndarray:
    """The smoothed level after every point.

    level[1] = y[1], then level[t] = alpha * y[t] + (1 - alpha) * level[t - 1].
    The forecast of y[t + 1] made at t is level[t].
    """
    train = np.asarray(train, float)
    level = np.empty(len(train))
    level[0] = train[0]
    for t in range(1, len(train)):
        level[t] = alpha * train[t] + (1.0 - alpha) * level[t - 1]
    return level


def ses_alpha(train: np.ndarray) -> float:
    """The weight with the lowest squared error one step ahead, inside ``train``."""
    train = np.asarray(train, float)
    if len(train) < 3:
        return 1.0
    # Every weight at once: one column of levels per weight.
    level = np.full(len(ALPHAS), train[0])
    cost = np.zeros(len(ALPHAS))
    for value in train[1:]:
        cost += (value - level) ** 2
        level = ALPHAS * value + (1.0 - ALPHAS) * level
    return float(ALPHAS[int(np.argmin(cost))])


def ses(train: np.ndarray, horizon: int, alpha: float | None = None) -> np.ndarray:
    """Simple exponential smoothing: repeat the last smoothed level."""
    alpha = ses_alpha(train) if alpha is None else alpha
    return np.full(horizon, float(ses_level(train, alpha)[-1]))


def theta(train: np.ndarray, horizon: int, alpha: float | None = None) -> np.ndarray:
    """The theta method: exponential smoothing plus half of the fitted trend.

    f[h] = level[T] + (b / 2) * ((1 - (1 - alpha)^T) / alpha + h - 1), where b is
    the slope of a straight line fitted to the series (Hyndman and Billah, 2003).
    """
    train = np.asarray(train, float)
    n = len(train)
    alpha = ses_alpha(train) if alpha is None else alpha
    slope = float(np.polyfit(np.arange(n), train, 1)[0]) if n > 1 else 0.0
    steps = np.arange(1, horizon + 1)
    ahead = (1.0 - (1.0 - alpha) ** n) / alpha + steps - 1.0
    return ses_level(train, alpha)[-1] + 0.5 * slope * ahead


def croston(train: np.ndarray, horizon: int, alpha: float = 0.1) -> np.ndarray:
    """Croston's method for a series that is mostly zeros.

    Smooth the sizes of the demands and the gaps between them separately, and
    forecast size / gap per period. A series with no demand yet forecasts zero.
    """
    train = np.asarray(train, float)
    at = np.flatnonzero(train > 0)
    if len(at) == 0:
        return np.zeros(horizon)
    gaps = np.diff(np.concatenate([[-1], at])).astype(float)
    size = ses_level(train[at], alpha)[-1]
    gap = ses_level(gaps, alpha)[-1]
    return np.full(horizon, float(size / gap))


# ------------------------------------------------------------- a repeating season


def seasonal_index(train: np.ndarray, period: int) -> np.ndarray:
    """What each position in the season multiplies the level by; the mean is 1.

    The ratio of the series to its centred moving average, averaged by position.
    A series with a value at or below zero, or shorter than three seasons, gets
    an index of all ones.
    """
    train = np.asarray(train, float)
    n = len(train)
    if period == 1 or n < 3 * period or np.any(train <= 0):
        return np.ones(period)
    weights = np.ones(period + 1) / period
    if period % 2 == 0:
        weights[0] = weights[-1] = 0.5 / period
    else:
        weights = np.ones(period) / period
    trend = np.convolve(train, weights, mode="valid")
    first = (len(weights) - 1) // 2  # the time of the first averaged value
    ratio = train[first : first + len(trend)] / trend
    position = (first + np.arange(len(ratio))) % period
    index = np.array([ratio[position == k].mean() for k in range(period)])
    return index / index.mean()


def seasonally(method, train: np.ndarray, horizon: int, period: int) -> np.ndarray:
    """Take the season out, forecast with ``method``, and put the season back."""
    train = np.asarray(train, float)
    index = seasonal_index(train, period)
    n = len(train)
    flat = train / index[np.arange(n) % period]
    return method(flat, horizon) * index[(n + np.arange(horizon)) % period]
