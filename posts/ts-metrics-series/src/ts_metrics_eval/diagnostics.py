"""What the forecast errors still hold: autocorrelation, and links between series."""

from __future__ import annotations

import numpy as np
from scipy import stats


def acf(x: np.ndarray, max_lag: int) -> np.ndarray:
    """Sample autocorrelations r[1], ..., r[max_lag] of a series.

    r[k] = sum_t (x[t] - mean)(x[t-k] - mean) / sum_t (x[t] - mean)^2
    """
    x = np.asarray(x, float)
    x = x - x.mean()
    total = float(x @ x)
    return np.array([float(x[k:] @ x[:-k]) / total for k in range(1, max_lag + 1)])


def ljung_box(x: np.ndarray, lags: int, fitted: int = 0) -> tuple[float, float]:
    """Ljung-Box test that the first ``lags`` autocorrelations are all zero.

    Q = n (n + 2) * sum over k of r[k]^2 / (n - k)

    Under the null hypothesis, Q is close to chi-squared with ``lags - fitted``
    degrees of freedom, where ``fitted`` counts the ARMA parameters that were
    estimated to produce the residuals.

    Returns:
        Q and its p-value.
    """
    n = len(x)
    r = acf(x, lags)
    q = n * (n + 2) * float(np.sum(r**2 / (n - np.arange(1, lags + 1))))
    dof = lags - fitted
    if dof <= 0:
        raise ValueError("need more lags than fitted parameters")
    return q, float(stats.chi2.sf(q, dof))


def white_band(n: int, level: float = 0.95) -> float:
    """Half-width of the band that holds ``level`` of white-noise autocorrelations."""
    return float(stats.norm.ppf(0.5 + level / 2) / np.sqrt(n))


def mean_correlation(errors: np.ndarray) -> float:
    """Average correlation between the columns of an (n, k) array of errors."""
    corr = np.corrcoef(np.asarray(errors, float), rowvar=False)
    k = corr.shape[0]
    return float((corr.sum() - k) / (k * (k - 1)))


def effective_count(k: int, rho: float) -> float:
    """How many independent series k equally correlated ones are worth.

    The variance of a mean of k variables with common correlation rho is
    (1 + (k - 1) rho) / k times one variable's, so the mean is as noisy as a mean
    of k / (1 + (k - 1) rho) independent ones.
    """
    return k / (1 + (k - 1) * rho)


def effective_count_matrix(errors: np.ndarray) -> float:
    """The same for unequal correlations and spreads.

    The mean of the k columns has variance (sum of all covariances) / k^2. A mean
    of n independent errors with the average variance, trace / k, has variance
    trace / (k n). Equating the two gives n = k * trace / (sum of all covariances).
    """
    cov = np.atleast_2d(np.cov(np.asarray(errors, float), rowvar=False))
    return float(cov.shape[0] * np.trace(cov) / cov.sum())
