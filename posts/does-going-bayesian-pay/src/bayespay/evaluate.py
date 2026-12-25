"""Scores, decision costs, paired comparisons and calibration."""

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit
from scipy.stats import t as student

from .penalised import log_loss_rows

RATIOS = (10, 3, 30)  # cost of the bad mistake over the mild one; 10 is the main one


# ---- decisions --------------------------------------------------------------


def best_quantile(costly, ratio):
    """The predictive quantile with the smallest expected cost at `ratio` to 1."""
    q = ratio / (1 + ratio)
    return q if costly == "short" else 1 - q


def numeric_mistakes(action, y, costly):
    """Units on the costly side and units on the mild side, row by row."""
    short, spare = np.maximum(y - action, 0), np.maximum(action - y, 0)
    return (short, spare) if costly == "short" else (spare, short)


def binary_mistakes(p, y, threshold):
    """Missed positives, and needless actions on negatives, row by row."""
    act = p >= threshold
    return ((y == 1) & ~act).astype(float), ((y == 0) & act).astype(float)


def tuned_threshold(oof, y, ratio):
    """The threshold that would have been cheapest on the out-of-fold chances."""
    order = np.argsort(oof)
    p, hit = oof[order], y[order]
    # acting on rows k and up misses the positives below k
    misses = np.concatenate([[0], np.cumsum(hit)])
    needless = np.concatenate([np.cumsum((1 - hit)[::-1])[::-1], [0]])
    cost = ratio * misses + needless
    cost[1:-1][p[1:] == p[:-1]] = np.inf  # tied chances cannot be separated
    edges = np.concatenate([[0], (p[1:] + p[:-1]) / 2, [1]])
    ties = edges[cost == cost.min()]
    return ties[np.argmin(np.abs(ties - 1 / (1 + ratio)))]


def score(data, pred, y, oof=None, y_train=None):
    """Every number the post uses, for one method on one test fold.

    `cost` acts on the whole predictive distribution, `plain` on its mean alone (or
    on a 50% threshold). `hurt` and `mild` split the 10-to-1 cost into its parts.
    """
    out = {}
    if data.binary:
        p = pred.mean
        out["score"] = log_loss_rows(y, p).mean()
        for k in RATIOS:
            hurt, mild = binary_mistakes(p, y, 1 / (1 + k))
            out[f"cost{k}"] = (k * hurt + mild).mean()
            if k == 10:
                out["hurt"], out["mild"] = hurt.mean(), mild.mean()
            hurt, mild = binary_mistakes(p, y, 0.5)
            out[f"plain{k}"] = (k * hurt + mild).mean()
            if oof is not None:
                hurt, mild = binary_mistakes(p, y, tuned_threshold(oof, y_train, k))
                out[f"tuned{k}"] = (k * hurt + mild).mean()
        return out
    out["score"] = np.sqrt(((y - pred.mean) ** 2).mean())
    for k in RATIOS:
        action = pred.quantile(best_quantile(data.costly, k))
        hurt, mild = numeric_mistakes(action, y, data.costly)
        out[f"cost{k}"] = (k * hurt + mild).mean()
        if k == 10:
            out["hurt"], out["mild"] = hurt.mean(), mild.mean()
            out["breach"] = (hurt > 0).mean()
        hurt, mild = numeric_mistakes(pred.mean, y, data.costly)
        out[f"plain{k}"] = (k * hurt + mild).mean()
    lo, hi = pred.interval(0.9)
    out["cover"] = ((lo <= y) & (y <= hi)).mean()
    out["width"] = (hi - lo).mean()
    return out


# ---- paired comparisons -----------------------------------------------------


def paired(diff, overlap=0.25, level=0.95):
    """Mean difference over splits with a corrected t interval.

    Splits reuse each other's rows, so the usual standard error is too small. The
    correction of Nadeau and Bengio (2003) adds test size over training size, here
    one fifth over four fifths, to 1 / (number of splits). It stays at 0.25 for the
    smaller training sets of a learning curve. The ratio stands for the rows that
    splits share: their test sets overlap as before, and small training sets share
    fewer rows, not more. In simulations of this design 0.25 was cautious at every
    size: 95% intervals covered the truth in more than 99% of data sets.
    """
    d = np.asarray(diff, float)
    se = np.sqrt((1 / len(d) + overlap) * d.var(ddof=1))
    half = student.ppf(0.5 + level / 2, len(d) - 1) * se
    return d.mean(), d.mean() - half, d.mean() + half


def verdict(lo, hi):
    """For a difference (Bayes minus penalised) in something we want small."""
    return "win" if hi < 0 else "loss" if lo > 0 else "tie"


# ---- calibration ------------------------------------------------------------


def reliability(p, y, bins=10):
    """Mean forecast and observed share in equally filled bins."""
    groups = np.array_split(np.argsort(p, kind="stable"), bins)
    return (
        np.array([p[g].mean() for g in groups]),
        np.array([y[g].mean() for g in groups]),
        np.array([len(g) for g in groups]),
    )


def calibration_error(p, y, bins=10):
    """Average gap between forecast and observed share, weighted by bin size."""
    forecast, share, n = reliability(p, y, bins)
    return float(np.abs(forecast - share) @ n / n.sum())


def calibration_slope(p, y):
    """Slope of the true log-odds on the forecast log-odds; below 1 is overconfident."""
    x = logit(np.clip(p, 1e-6, 1 - 1e-6))

    def loss(b):
        eta = b[0] + b[1] * x
        miss = expit(eta) - y
        value = np.logaddexp(0, eta).sum() - y @ eta
        return value, np.array([miss.sum(), miss @ x])

    return float(minimize(loss, [0.0, 1.0], jac=True, method="BFGS").x[1])
