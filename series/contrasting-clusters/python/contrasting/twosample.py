"""Tests of whether two groups differ, on all their features at once.

Each function takes the two groups as (rows x features) arrays ``A`` and ``B``.
The groups must be fixed before the data are looked at: on clusters found in the
same rows, every p-value here is too small (Part 2 of the series).
"""

import numpy as np
from scipy import stats
from scipy.spatial import distance
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler


def min_feature_test(A, B) -> float:
    """One t-test per feature, Bonferroni-corrected: the smallest p times the count.

    A feature constant in both groups has no t-test and is left out of both.
    """
    p = stats.ttest_ind(A, B, axis=0).pvalue
    p = p[np.isfinite(p)]
    return float(min(1.0, p.min() * len(p))) if len(p) else float("nan")


def hotelling(A, B) -> dict:
    """Hotelling's two-sample T^2 test, with the Mahalanobis distance it rests on.

    Uses the pooled covariance; needs more rows than features. Returns ``D`` (the
    Mahalanobis distance between the group means), ``T2`` and the F-test ``p``.
    """
    A, B = np.asarray(A, float), np.asarray(B, float)
    na, nb, q = len(A), len(B), A.shape[1]
    delta = A.mean(0) - B.mean(0)
    S = ((na - 1) * np.cov(A, rowvar=False) + (nb - 1) * np.cov(B, rowvar=False)) / (
        na + nb - 2
    )
    d2 = float(delta @ np.linalg.solve(np.atleast_2d(S), delta))
    t2 = na * nb / (na + nb) * d2
    f = (na + nb - q - 1) / (q * (na + nb - 2)) * t2
    return {"D": np.sqrt(d2), "T2": t2, "p": float(stats.f.sf(f, q, na + nb - q - 1))}


def energy_distance(A, B) -> float:
    """The energy distance 2 E|A - B| - E|A - A'| - E|B - B'| (V-statistic, as dcor)."""
    return float(energy_test(A, B, resamples=0)["statistic"])


def energy_test(A, B, resamples: int = 199, seed: int = 0) -> dict:
    """Permutation test of the energy distance between the two groups.

    The distance matrix is computed once and every permutation is scored from it
    in one matrix product, which is several times faster than recomputing it per
    permutation. The p-value is (1 + exceedances) / (1 + resamples), as in dcor,
    so ``p <= alpha`` has level exactly ``alpha`` when ``alpha * (1 + resamples)``
    is a whole number. Returns ``statistic`` and ``p``.
    """
    X = np.vstack([np.asarray(A, float), np.asarray(B, float)])
    na, n = len(A), len(X)
    M = distance.cdist(X, X)
    rng = np.random.default_rng(seed)
    in_a = np.zeros((resamples + 1, n))
    in_a[0, :na] = 1  # the observed split comes first
    for r in range(1, resamples + 1):
        in_a[r, rng.permutation(n)[:na]] = 1
    in_b = 1 - in_a
    nb = n - na
    s_ab = np.einsum("ri,ri->r", in_a @ M, in_b)
    s_aa = np.einsum("ri,ri->r", in_a @ M, in_a)
    s_bb = np.einsum("ri,ri->r", in_b @ M, in_b)
    stat = 2 * s_ab / (na * nb) - s_aa / na**2 - s_bb / nb**2
    p = (1 + np.sum(stat[1:] >= stat[0])) / (1 + resamples)
    return {"statistic": float(stat[0]), "p": float(p)}


def classifier_test(A, B, seed: int = 0, model=None) -> dict:
    """A classifier two-sample test: train on half the rows, score the other half.

    Under no difference the held-out accuracy is a binomial draw with success rate
    one half. The default model is a logistic regression on the features, their
    squares and their pairwise products, so it can see a change in correlation.
    Returns the held-out ``accuracy`` and the one-sided binomial ``p``.
    """
    X = np.vstack([A, B])
    y = np.r_[np.ones(len(A)), np.zeros(len(B))]
    order = np.random.default_rng(seed).permutation(len(y))
    train, test = order[::2], order[1::2]
    if model is None:
        model = make_pipeline(
            PolynomialFeatures(2, include_bias=False),
            StandardScaler(),
            LogisticRegression(max_iter=2000),
        )
    hits = int((model.fit(X[train], y[train]).predict(X[test]) == y[test]).sum())
    p = stats.binomtest(hits, len(test), 0.5, alternative="greater").pvalue
    return {"accuracy": hits / len(test), "p": float(p)}


def box_m(A, B) -> dict:
    """Box's M test that two groups share a covariance matrix (chi-square approximation).

    Sensitive to non-normality as well as to unequal covariance (Box 1949).
    Returns ``M``, the chi-square statistic ``chi2`` and ``p``.
    """
    A, B = np.asarray(A, float), np.asarray(B, float)
    q, groups = A.shape[1], [A, B]
    dof = [len(G) - 1 for G in groups]
    covs = [np.atleast_2d(np.cov(G, rowvar=False)) for G in groups]
    pooled = sum(f * S for f, S in zip(dof, covs, strict=True)) / sum(dof)
    logdet = [np.linalg.slogdet(S)[1] for S in covs]
    m = sum(dof) * np.linalg.slogdet(pooled)[1] - sum(
        f * ld for f, ld in zip(dof, logdet, strict=True)
    )
    c = (
        (2 * q**2 + 3 * q - 1)
        / (6 * (q + 1))
        * (sum(1 / f for f in dof) - 1 / sum(dof))
    )
    chi2 = m * (1 - c)
    df = q * (q + 1) / 2
    return {"M": float(m), "chi2": float(chi2), "p": float(stats.chi2.sf(chi2, df))}


def ks2d_statistic(A, B) -> float:
    """Fasano and Franceschini's two-dimensional Kolmogorov-Smirnov statistic.

    Every row of either group is used as an origin; at each, the four quadrants'
    shares of ``A`` and of ``B`` are compared, and the largest gap is kept.
    """
    A, B = np.asarray(A, float), np.asarray(B, float)
    origins = np.vstack([A, B])

    def quadrant_shares(X):
        right = X[None, :, 0] > origins[:, None, 0]
        up = X[None, :, 1] > origins[:, None, 1]
        return np.stack(
            [
                (right & up).mean(1),
                (~right & up).mean(1),
                (~right & ~up).mean(1),
                (right & ~up).mean(1),
            ]
        )

    return float(np.abs(quadrant_shares(A) - quadrant_shares(B)).max())


def ks2d_test(A, B, resamples: int = 199, seed: int = 0) -> dict:
    """Permutation test of the two-dimensional Kolmogorov-Smirnov statistic."""
    X = np.vstack([np.asarray(A, float), np.asarray(B, float)])
    na = len(A)
    observed = ks2d_statistic(X[:na], X[na:])
    rng = np.random.default_rng(seed)
    null = np.empty(resamples)
    for r in range(resamples):
        order = rng.permutation(len(X))
        null[r] = ks2d_statistic(X[order[:na]], X[order[na:]])
    p = (1 + np.sum(null >= observed)) / (1 + resamples)
    return {"statistic": observed, "p": float(p)}
