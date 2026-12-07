"""Comparing two clusters' copulas: how features move together, marginals removed.

Every function works on ranks, so an increasing transform of any feature inside
either cluster leaves its result unchanged. The groups must be fixed before the
data are looked at: on clusters found in the same rows, the p-values are too small
(Part 2 of the series).
"""

import numpy as np
from scipy import stats

from .dependence import pseudo_observations


def normal_scores(X) -> np.ndarray:
    """Pseudo-observations pushed through the standard normal quantile function.

    The copula moves from the unit square to the whole plane, where a smooth
    density and a kernel have no boundary to fall off.
    """
    return stats.norm.ppf(pseudo_observations(X))


def empirical_copula(U, at) -> np.ndarray:
    """The share of rows of ``U`` lying below and left of each row of ``at``."""
    U, at = np.asarray(U, float), np.asarray(at, float)
    out = np.empty(len(at))
    for i in range(0, len(at), 500):  # 500 points at a time bounds the memory
        out[i : i + 500] = (U[None, :, :] <= at[i : i + 500, None, :]).all(-1).mean(1)
    return out


def cvm_statistic(UA, UB) -> float:
    """Cramér-von Mises distance between two empirical copulas.

    The squared gap between the two copulas, averaged over both clusters'
    pseudo-observations and scaled by ``na nb / (na + nb)``.
    """
    W = np.vstack([UA, UB])
    gap = empirical_copula(UA, W) - empirical_copula(UB, W)
    na, nb = len(UA), len(UB)
    return float(na * nb / (na + nb) * np.mean(gap**2))


def permutation_test(A, B, statistic, transform, resamples: int = 199, seed: int = 0):
    """Permutation test of a statistic on rank-transformed clusters.

    Each cluster is transformed on its own ranks first, so its marginals drop
    out. The transformed rows are then pooled and split at random, and each
    random half is re-ranked before the statistic is computed. Under equal
    copulas the pooled rows are exchangeable whatever the marginals, which a
    permutation of the raw rows would not be. The p-value is
    (1 + exceedances) / (1 + resamples). Returns ``statistic`` and ``p``.
    """
    TA, TB = transform(A), transform(B)
    pooled, na = np.vstack([TA, TB]), len(TA)
    observed = statistic(TA, TB)
    rng = np.random.default_rng(seed)
    null = np.empty(resamples)
    for r in range(resamples):
        order = rng.permutation(len(pooled))
        null[r] = statistic(
            transform(pooled[order[:na]]), transform(pooled[order[na:]])
        )
    p = (1 + np.sum(null >= observed)) / (1 + resamples)
    return {"statistic": float(observed), "p": float(p)}


def copula_test(A, B, resamples: int = 199, seed: int = 0) -> dict:
    """Two-sample test that two clusters share a copula (Cramér-von Mises, permutation).

    The permutation version of the test of Rémillard & Scaillet (2009), who
    calibrate the same statistic with a multiplier bootstrap instead.
    """
    return permutation_test(A, B, cvm_statistic, pseudo_observations, resamples, seed)


def tail_dependence(X, q: float = 0.1) -> dict:
    """Empirical lower and upper tail dependence at level ``q``.

    ``lower`` is the chance that the second feature is in its bottom ``q`` given
    that the first is, ``P(V <= q | U <= q)``; ``upper`` is the same for the top
    ``q``. Both are near ``q`` under independence and near 1 when the features
    reach their extremes together.
    """
    U = pseudo_observations(X)
    # by rank, so both tails hold the same k rows of each feature
    R, n = np.round(U * (len(U) + 1)), len(U)
    k = int(np.floor(q * (n + 1) + 1e-9))
    if k < 1:
        raise ValueError(f"q = {q} leaves no rows in a tail of {n} rows")
    low, high = R <= k, R > n - k
    return {
        "lower": float((low[:, 0] & low[:, 1]).sum() / low[:, 0].sum()),
        "upper": float((high[:, 0] & high[:, 1]).sum() / high[:, 0].sum()),
    }


def corner_counts(X, bins: int = 5) -> np.ndarray:
    """Counts of pseudo-observations in a ``bins`` x ``bins`` grid on the unit square.

    Row 0 is the bottom of the second feature; column 0 the bottom of the first.
    Under independence every cell expects ``n / bins**2``.
    """
    U = pseudo_observations(X)
    idx = np.minimum((U * bins).astype(int), bins - 1)
    out = np.zeros((bins, bins), int)
    np.add.at(out, (idx[:, 1], idx[:, 0]), 1)
    return out
