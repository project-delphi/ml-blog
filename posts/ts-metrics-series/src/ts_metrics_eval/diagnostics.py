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


def long_run_variance(x: np.ndarray, lags: int) -> float:
    """Variance of sqrt(n) times the mean of an autocorrelated series.

    s = c[0] + 2 * sum over k = 1..lags of w[k] c[k],    w[k] = 1 - k / (lags + 1)

    c[k] is the autocovariance at lag k. The weights w (Newey and West, 1987) keep
    s from going negative. With ``lags = 0`` it is the plain variance c[0].
    """
    if lags < 0:
        raise ValueError("lags must not be negative")
    x = np.asarray(x, float)
    n = len(x)
    x = x - x.mean()
    s = float(x @ x) / n
    for k in range(1, min(lags, n - 1) + 1):
        s += 2 * (1 - k / (lags + 1)) * float(x[k:] @ x[:-k]) / n
    return s


def effective_length(x: np.ndarray, lags: int) -> float:
    """How many independent values the n autocorrelated values of x are worth.

    The mean of x has variance s / n, with s the long-run variance. A mean of m
    independent values of the same spread has variance c[0] / m. Equating the two
    gives m = n c[0] / s.
    """
    x = np.asarray(x, float)
    return len(x) * float(np.var(x)) / long_run_variance(x, lags)


def diebold_mariano(loss_a: np.ndarray, loss_b: np.ndarray, lags: int) -> dict:
    """Test that two forecasts have the same mean loss (Diebold and Mariano, 1995).

    d[t] = loss_a[t] - loss_b[t], one value per origin. The statistic is
    mean(d) / sqrt(s / n), with s the long-run variance of d over ``lags`` lags,
    and it is compared with a standard normal. ``lags = 0`` is the paired test
    that takes the d[t] to be independent.

    Returns:
        The mean difference, its standard error, the statistic and the two-sided
        p-value, under the keys ``mean``, ``se``, ``statistic`` and ``p``.
    """
    d = np.asarray(loss_a, float) - np.asarray(loss_b, float)
    mean = float(d.mean())
    se = float(np.sqrt(long_run_variance(d, lags) / len(d)))
    if se > 0:
        statistic = mean / se
    else:  # every difference is the same
        statistic = 0.0 if mean == 0 else float(np.copysign(np.inf, mean))
    return {
        "mean": mean,
        "se": se,
        "statistic": statistic,
        "p": float(2 * stats.norm.sf(abs(statistic))),
    }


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
