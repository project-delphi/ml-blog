"""Comparing two clusters of documents on sparse counts."""

import numpy as np
from scipy import stats


def log_odds_dirichlet(count_a, count_b, prior=1.0):
    """Log-odds ratio of each feature, with a Dirichlet prior's pseudo-counts.

    Monroe, Colaresi and Quinn's estimator. ``prior`` is the pseudo-count added to
    every feature (a number, for a flat prior) or one per feature. A flat prior
    pulls rarely seen features towards no difference. An informative prior must
    take its frequencies from a background independent of the two clusters: made
    proportional to the clusters' own counts, it gives every feature seen in only
    one cluster the same log-odds, however rarely it was seen. Returns ``delta``
    (cluster A over B, in log-odds) and its z-score ``delta / sd``.
    """
    ya, yb = np.asarray(count_a, float), np.asarray(count_b, float)
    na, nb = ya.sum(), yb.sum()
    alpha = np.broadcast_to(np.asarray(prior, float), ya.shape)
    a0 = alpha.sum()
    delta = np.log((ya + alpha) / (na + a0 - ya - alpha)) - np.log(
        (yb + alpha) / (nb + a0 - yb - alpha)
    )
    sd = np.sqrt(1 / (ya + alpha) + 1 / (yb + alpha))
    return delta, delta / sd


def min_attainable_p(support, n_a: int, n_b: int):
    """The smallest one-sided p-value a feature in ``support`` documents can reach.

    The most extreme split puts every one of its documents in the smaller cluster,
    the least likely place for all of them to land by chance; Fisher's exact test
    then gives the hypergeometric probability of that split.
    A feature whose smallest attainable p-value exceeds the threshold can never be
    called different, whatever its counts.
    """
    s = np.asarray(support)
    small, n = min(n_a, n_b), n_a + n_b
    # with more documents than the smaller cluster holds, the extreme split fills it
    # (or, rarer still, leaves it empty); take whichever end is less likely
    full = stats.hypergeom.pmf(np.minimum(s, small), n, small, s)
    empty = stats.hypergeom.pmf(np.maximum(0, s - (n - small)), n, small, s)
    return np.minimum(full, empty)
