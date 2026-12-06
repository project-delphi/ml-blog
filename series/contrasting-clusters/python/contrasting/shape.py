"""Comparing two clusters' distributions of one feature beyond the mean."""

import warnings

import numpy as np
from scipy import stats


def _grid(n: int) -> np.ndarray:
    return (np.arange(n) + 0.5) / n


def wasserstein_parts(a, b, grid: int = 1000) -> dict:
    """Split the squared 2-Wasserstein distance into location, size and shape.

    Irpino and Verde's decomposition of the squared distance between two quantile
    functions: ``(mean_a - mean_b)**2`` (location), ``(sd_a - sd_b)**2`` (size), and
    ``2 sd_a sd_b (1 - r)`` (shape), where ``r`` correlates the two quantile
    functions. The quantile functions are evaluated on ``grid`` equally spaced
    probabilities, on which the three parts sum exactly to the distance.
    """
    p = _grid(grid)
    qa, qb = np.quantile(a, p), np.quantile(b, p)
    ma, mb, sa, sb = qa.mean(), qb.mean(), qa.std(), qb.std()
    r = np.corrcoef(qa, qb)[0, 1]
    parts = {
        "location": (ma - mb) ** 2,
        "size": (sa - sb) ** 2,
        "shape": 2 * sa * sb * (1 - r),
    }
    parts["total"] = float(np.mean((qa - qb) ** 2))
    return parts


def shift_function(a, b, probs=None, resamples: int = 1000, seed: int = 0) -> dict:
    """Quantiles of ``a`` minus those of ``b``, with bootstrap percentile intervals.

    Doksum's shift function, estimated at ``probs`` (deciles by default): how far
    each part of ``a``'s distribution sits from the same part of ``b``'s. Each
    cluster is resampled separately. The intervals are pointwise, 95%.
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    probs = np.arange(1, 10) / 10 if probs is None else np.asarray(probs)
    rng = np.random.default_rng(seed)
    boot = np.quantile(rng.choice(a, (resamples, len(a))), probs, axis=1) - np.quantile(
        rng.choice(b, (resamples, len(b))), probs, axis=1
    )
    lo, hi = np.quantile(boot, [0.025, 0.975], axis=1)
    return {
        "probs": probs,
        "diff": np.quantile(a, probs) - np.quantile(b, probs),
        "lo": lo,
        "hi": hi,
    }


def beyond_the_mean(a, b, resamples: int = 999, seed: int = 0) -> dict:
    """P-values of four tests of two samples, each sensitive to a different layer.

    Welch's t (location), Brown-Forsythe's Levene (spread), Kolmogorov-Smirnov
    (largest gap between the distribution functions) and the k-sample
    Anderson-Darling test with permutation p-values (the whole distribution,
    weighting the tails). ``resamples=0`` takes Anderson-Darling's p-value from
    SciPy's table instead, which caps it at 0.25 and floors it at 0.001: fast
    enough for simulations, and exact enough to compare with 0.05.
    """
    perm = (
        stats.PermutationMethod(n_resamples=resamples, random_state=seed)
        if resamples
        else None
    )
    with warnings.catch_warnings():  # the table's cap and floor, documented above
        warnings.filterwarnings("ignore", message="p-value (capped|floored)")
        ad = stats.anderson_ksamp([a, b], variant="midrank", method=perm).pvalue
    return {
        "Welch t": stats.ttest_ind(a, b, equal_var=False).pvalue,
        "Levene": stats.levene(a, b, center="median").pvalue,
        "Kolmogorov-Smirnov": stats.ks_2samp(a, b).pvalue,
        "Anderson-Darling": ad,
    }
