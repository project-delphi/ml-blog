"""Box-Cox transforms and the way back.

A model fitted to w = g(y) forecasts w. Two things have to happen before it is
scored: the forecast goes back to the scale of y, and the forecaster decides which
summary of y it wants, because the way back does not keep the mean.

    g(y) = log y                    when lam = 0
    g(y) = (y**lam - 1) / lam       otherwise

If w is normal with mean mu and sd s, then g^-1(mu) is the *median* of y. The mean
of y is larger when lam < 1, and ``inverse_mean`` gives it (exactly for the log, to
second order otherwise).
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def forward(y: np.ndarray, lam: float) -> np.ndarray:
    """Box-Cox transform of positive values. ``lam = 0`` is the logarithm."""
    y = np.asarray(y, float)
    if np.any(y <= 0):
        raise ValueError("Box-Cox needs positive values")
    return np.log(y) if lam == 0 else (y**lam - 1) / lam


def inverse(w: np.ndarray, lam: float) -> np.ndarray:
    """Undo ``forward``. Applied to a mean on the w scale, it gives a median of y.

    A value of w below the range of the transform comes back as 0. With
    ``lam = 1`` there is no transform to speak of, and w + 1 comes back as it is.
    """
    w = np.asarray(w, float)
    if lam == 0:
        return np.exp(w)
    if lam == 1:
        return w + 1.0
    return np.maximum(lam * w + 1, 0.0) ** (1 / lam)


def inverse_mean(mean: np.ndarray, sd: np.ndarray, lam: float) -> np.ndarray:
    """Return the mean of y when w is normal with this mean and sd.

    For the log this is exp(mean + sd**2 / 2), which is exact. For other lam it is
    the second-order formula of Hyndman and Athanasopoulos (2021, section 5.6):

        g^-1(mean) * [1 + sd**2 * (1 - lam) / (2 * (lam * mean + 1)**2)]
    """
    mean, sd = np.asarray(mean, float), np.asarray(sd, float)
    if lam == 0:
        return np.exp(mean + sd**2 / 2)
    return inverse(mean, lam) * (1 + sd**2 * (1 - lam) / (2 * (lam * mean + 1) ** 2))


def inverse_quantile(
    mean: np.ndarray, sd: np.ndarray, lam: float, tau: float
) -> np.ndarray:
    """Return the tau-quantile of y. Quantiles survive any increasing transform."""
    return inverse(
        np.asarray(mean, float) + stats.norm.ppf(tau) * np.asarray(sd, float), lam
    )


def guerrero(y: np.ndarray, period: int, grid: np.ndarray | None = None) -> float:
    """Choose lam by Guerrero's (1993) rule: steady spread across the seasons.

    Cut the series into whole seasons. For each, divide its sd by its mean to the
    power 1 - lam. The chosen lam makes those ratios as equal as possible (smallest
    coefficient of variation).
    """
    y = np.asarray(y, float)
    grid = np.linspace(-1, 2, 61) if grid is None else grid
    size = max(period, 2)
    whole = len(y) // size
    blocks = y[len(y) - whole * size :].reshape(whole, size)
    means, sds = blocks.mean(axis=1), blocks.std(axis=1, ddof=1)
    spread = []
    for lam in grid:
        ratio = sds / means ** (1 - lam)
        spread.append(ratio.std(ddof=1) / ratio.mean())
    return float(grid[int(np.argmin(spread))])
