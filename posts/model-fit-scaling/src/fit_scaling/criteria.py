"""Fit criteria that charge for complexity, all in one currency.

AIC, AICc, BIC, WAIC and LOO are usually quoted as a deviance: minus twice a
log-likelihood, summed over the rows. Divided by 2n they become *nats per row*, the unit of
the log loss, so a criterion and a held-out log loss can share an axis:

    AIC / 2n  = in-sample log loss + d / n
    AICc / 2n = in-sample log loss + d / (n - d - 1)
    BIC / 2n  = in-sample log loss + d * log(n) / (2n)

Here d is the number of fitted parameters, or the effective degrees of freedom of a
penalised fit. Every function returns nats per row, except Mallows' Cp, which lives on the
scale of the squared error.
"""

from __future__ import annotations

import numpy as np
from scipy.special import logsumexp


def aic(loss: float, d: float, n: int) -> float:
    """In-sample loss per row plus d/n."""
    return float(loss + d / n)


def aicc(loss: float, d: float, n: int) -> float:
    """AIC with the small-sample correction; undefined (inf) once d reaches n - 1."""
    return float(loss + d / (n - d - 1)) if d < n - 1 else float("inf")


def bic(loss: float, d: float, n: int) -> float:
    """In-sample loss per row plus d log(n) / 2n."""
    return float(loss + d * np.log(n) / (2 * n))


def mallows_cp(mse: float, noise: float, d: float, n: int) -> float:
    """Cp as an estimate of the squared error on new outcomes: mse + 2 d noise / n.

    ``noise`` is the error variance, taken from a model with little bias. The textbook
    statistic is a linear function of this one: Cp = n * (estimate / noise) - n.
    """
    return float(mse + 2 * d * noise / n)


def waic(draws: np.ndarray) -> dict[str, float]:
    """WAIC from an S x n matrix of log-likelihoods, one row per posterior draw."""
    draws = np.asarray(draws, dtype=float)
    lppd = logsumexp(draws, axis=0) - np.log(len(draws))
    penalty = draws.var(axis=0, ddof=1)
    return {
        "waic": float(-(lppd - penalty).mean()),
        "waic_d": float(penalty.sum()),
        # Vehtari, Gelman and Gabry (2017): a term above 0.4 makes WAIC unreliable.
        "waic_flagged": float((penalty > 0.4).mean()),
    }


def _fit_tails(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Fit a generalised Pareto to every row of x (sorted, positive).

    The estimator of Zhang and Stephens (2009), with the weak prior on the shape that the
    ``loo`` package uses. Returns the shape k and the scale of every row.
    """
    m = x.shape[1]
    grid = 30 + int(np.sqrt(m))
    steps = np.arange(1, grid + 1) - 0.5
    quartile = x[:, int(m / 4 + 0.5) - 1]
    theta = 1 / x[:, -1:] + (1 - np.sqrt(grid / steps)) / (3 * quartile[:, None])
    k = np.log1p(-theta[:, :, None] * x[:, None, :]).mean(axis=2)
    fit = m * (np.log(-theta / k) - k - 1)
    weight = np.exp(fit - logsumexp(fit, axis=1, keepdims=True))
    theta_hat = (theta * weight).sum(axis=1)
    shape = np.log1p(-theta_hat[:, None] * x).mean(axis=1)
    scale = -shape / theta_hat
    return shape * m / (m + 10) + 5 / (m + 10), scale


def psis_loo(draws: np.ndarray, chunk: int = 256) -> dict[str, float | np.ndarray]:
    """Leave-one-out log predictive density by Pareto-smoothed importance sampling.

    ``draws`` is the S x n matrix of log-likelihoods. The method and its diagnostic k-hat are
    those of Vehtari et al. (2024): a row with k-hat above 0.7 cannot be trusted.
    """
    draws = np.asarray(draws, dtype=float)
    s, n = draws.shape
    tail = max(5, int(3 * np.sqrt(s)) if s > 225 else s // 5)
    shapes, elpd = np.empty(n), np.empty(n)
    ranks = (np.arange(1, tail + 1) - 0.5) / tail
    for start in range(0, n, chunk):
        part = draws[:, start : start + chunk].T  # rows are observations
        ratio = -part - (-part).max(axis=1, keepdims=True)
        order = np.argsort(ratio, axis=1)
        sorted_ratio = np.take_along_axis(ratio, order, axis=1)
        cut = sorted_ratio[:, -tail - 1]
        top = sorted_ratio[:, -tail:]
        excess = -np.exp(top) * np.expm1(cut[:, None] - top)
        fine = excess[:, 0] > 1e-300  # ties at the cut leave no tail to smooth
        shape = np.full(len(part), np.inf)
        smooth = sorted_ratio.copy()
        if fine.any():
            k, scale = _fit_tails(excess[fine])
            shape[fine] = k
            with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                quantile = scale[:, None] * np.expm1(-k[:, None] * np.log1p(-ranks))
                quantile = quantile / k[:, None] + np.exp(cut[fine])[:, None]
            good = np.isfinite(k)
            rows = np.flatnonzero(fine)[good]
            smooth[rows, -tail:] = np.minimum(np.log(quantile[good]), 0.0)
        flat = ~fine & (np.ptp(ratio, axis=1) < 1e-12)
        shape[flat] = -np.inf  # a row that no draw disagrees about
        weights = np.empty_like(ratio)
        np.put_along_axis(weights, order, smooth, axis=1)
        weights -= logsumexp(weights, axis=1, keepdims=True)
        elpd[start : start + chunk] = logsumexp(weights + part, axis=1)
        shapes[start : start + chunk] = shape
    lppd = logsumexp(draws, axis=0) - np.log(s)
    return {
        "loo": float(-elpd.mean()),
        "loo_d": float((lppd - elpd).sum()),
        "khat_bad": float((shapes > 0.7).mean()),
        "khat_max": float(shapes.max()),
        "khat": shapes,
        "pointwise": elpd,
    }
