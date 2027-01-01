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
