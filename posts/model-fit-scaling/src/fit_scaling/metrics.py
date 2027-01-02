"""Scoring rules, their decompositions, calibration checks and ranking metrics.

Orientation, checked in ``tests/test_metrics.py``: every *score* and every *error* is
lower-is-better, every *skill* and every ranking metric is higher-is-better.

Letters, the same in the posts and in the code:

* ``f`` is a forecast: a probability of class 1, a row of class probabilities, or the
  predicted value of a regression;
* ``y`` is the outcome;
* ``p`` is reserved for the number of features, so no probability is ever called p.
"""

from __future__ import annotations

import numpy as np
from scipy.special import expit, log_softmax, logit
from scipy.stats import norm, rankdata

CLIP = 1e-15  # the smallest probability a forecast may give


# ---- shapes -------------------------------------------------------------------------


def as_matrix(f: np.ndarray) -> np.ndarray:
    """Class probabilities as an n x K matrix; a binary vector becomes two columns."""
    f = np.asarray(f, dtype=float)
    return np.column_stack([1 - f, f]) if f.ndim == 1 else f


def clip_rows(f: np.ndarray) -> np.ndarray:
    """Keep probabilities away from 0 and make every row add up to 1."""
    g = np.clip(as_matrix(f), CLIP, 1.0)
    return g / g.sum(axis=1, keepdims=True)


def one_hot(y: np.ndarray, classes: int) -> np.ndarray:
    """The outcomes as an n x K matrix of zeros and ones."""
    return np.eye(classes)[np.asarray(y, dtype=int)]


# ---- proper scores for probabilities --------------------------------------------------


def log_loss(f: np.ndarray, y: np.ndarray) -> float:
    """Mean of -log(probability given to what happened), in nats."""
    g = clip_rows(f)
    return float(-np.log(g[np.arange(len(g)), np.asarray(y, dtype=int)]).mean())


def brier(f: np.ndarray, y: np.ndarray) -> float:
    """Mean squared gap between forecast and outcome.

    Binary forecasts (a vector) use (f - y)^2, which runs from 0 to 1. With K classes the
    squares are added over the classes, which runs from 0 to 2.
    """
    f = np.asarray(f, dtype=float)
    if f.ndim == 1:
        return float(np.mean((f - y) ** 2))
    return float(np.mean(((f - one_hot(y, f.shape[1])) ** 2).sum(axis=1)))


def rps(f: np.ndarray, y: np.ndarray) -> float:
    """Ranked probability score for ordered classes: Brier scores of 'class k or lower'."""
    f = as_matrix(f)
    gap = np.cumsum(f, axis=1) - np.cumsum(one_hot(y, f.shape[1]), axis=1)
    return float(np.mean((gap[:, :-1] ** 2).sum(axis=1)))


def expected_log_loss(f: np.ndarray, truth: np.ndarray) -> float:
    """The log loss a forecast earns on average when the true probabilities are known."""
    return float(-(as_matrix(truth) * np.log(clip_rows(f))).sum(axis=1).mean())


def expected_brier(f: np.ndarray, truth: np.ndarray) -> float:
    """The Brier score a forecast earns on average when the true probabilities are known."""
    f, truth = np.asarray(f, dtype=float), np.asarray(truth, dtype=float)
    if f.ndim == 1:
        return float(np.mean((f - truth) ** 2 + truth * (1 - truth)))
    return float(np.mean(((f - truth) ** 2 + truth * (1 - truth)).sum(axis=1)))


def skill(score: float, reference: float) -> float:
    """1 for a perfect score, 0 for the reference forecast, negative when worse than it."""
    return float(1 - score / reference)


# ---- proper scores for predictive distributions ----------------------------------------


def crps_gaussian(mean: np.ndarray, sd: np.ndarray, y: np.ndarray) -> float:
    """Continuous ranked probability score of a normal forecast, in the units of y."""
    sd = np.maximum(sd, 1e-12)
    z = (np.asarray(y) - mean) / sd
    each = sd * (z * (2 * norm.cdf(z) - 1) + 2 * norm.pdf(z) - 1 / np.sqrt(np.pi))
    return float(np.mean(each))


def gaussian_log_score(mean: np.ndarray, sd: np.ndarray, y: np.ndarray) -> float:
    """Mean of -log(density of a normal forecast at what happened).

    A forecast that claims to have no error at all scores infinity as soon as it is wrong.
    """
    if np.min(sd) <= 0:
        return float("inf")
    z = (np.asarray(y) - mean) / sd
    return float(np.mean(0.5 * np.log(2 * np.pi * sd**2) + 0.5 * z**2))


def rps_gaussian(
    mean: np.ndarray, sd: np.ndarray, y: np.ndarray, edges: np.ndarray
) -> float:
    """Ranked probability score of a normal forecast on the ordered bands cut by edges."""
    sd = np.maximum(np.broadcast_to(sd, np.shape(mean)), 1e-12)
    below = norm.cdf(
        (np.asarray(edges)[None, :] - np.asarray(mean)[:, None]) / sd[:, None]
    )
    happened = (np.asarray(y)[:, None] <= np.asarray(edges)[None, :]).astype(float)
    return float(np.mean(((below - happened) ** 2).sum(axis=1)))


# ---- decompositions ---------------------------------------------------------------------


def bin_index(f: np.ndarray, bins: int = 10, strategy: str = "width") -> np.ndarray:
    """The bin of every forecast: equal steps ("width") or equal numbers ("count")."""
    f = np.asarray(f, dtype=float)
    if strategy == "width":
        lo, hi = (0.0, 1.0) if f.min() >= 0 and f.max() <= 1 else (f.min(), f.max())
        if hi <= lo:
            return np.zeros(len(f), dtype=int)
        return np.clip(((f - lo) / (hi - lo) * bins).astype(int), 0, bins - 1)
    if strategy == "count":
        # Ties share a bin, so equal forecasts are never split.
        ranks = rankdata(f, method="average") - 0.5
        return np.clip((ranks / len(f) * bins).astype(int), 0, bins - 1)
    raise ValueError(f"unknown binning strategy: {strategy}")


def reliability_curve(
    f: np.ndarray, y: np.ndarray, bins: int = 10, strategy: str = "width"
) -> dict[str, np.ndarray]:
    """Mean forecast, mean outcome and number of rows in every bin that holds a row.

    ``bin`` says which bins these are, so that the curves of several seeds can be pooled.
    """
    f, y = np.asarray(f, dtype=float), np.asarray(y, dtype=float)
    where = bin_index(f, bins, strategy)
    count = np.bincount(where, minlength=bins)
    keep = count > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        mean_f = np.bincount(where, f, bins) / count
        mean_y = np.bincount(where, y, bins) / count
    return {
        "bin": np.flatnonzero(keep),
        "forecast": mean_f[keep],
        "outcome": mean_y[keep],
        "count": count[keep],
    }


def murphy(
    f: np.ndarray, y: np.ndarray, bins: int = 10, strategy: str = "width"
) -> dict[str, float]:
    """Murphy's split of a mean squared score, exact for any binning.

    ``score = reliability - resolution + uncertainty + within``. The last term is what is
    left over when forecasts that differ share a bin (Stephenson et al. 2008): their spread
    inside the bin minus twice their covariance with the outcome. It is 0 when all the
    forecasts of a bin are equal, which is Murphy's (1973) case. The same split holds for
    the squared error of a regression, where ``uncertainty`` is the variance of y.
    """
    f, y = np.asarray(f, dtype=float), np.asarray(y, dtype=float)
    where = bin_index(f, bins, strategy)
    count = np.bincount(where, minlength=bins).astype(float)
    safe = np.maximum(count, 1)
    mean_f = np.bincount(where, f, bins) / safe
    mean_y = np.bincount(where, y, bins) / safe
    n, base = len(f), y.mean()
    df, dy = f - mean_f[where], y - mean_y[where]
    return {
        "reliability": float((count * (mean_f - mean_y) ** 2).sum() / n),
        "resolution": float((count * (mean_y - base) ** 2).sum() / n),
        "uncertainty": float(np.mean((y - base) ** 2)),
        "within": float(np.mean(df**2) - 2 * np.mean(df * dy)),
    }


def brier_decomposition(
    f: np.ndarray, y: np.ndarray, bins: int = 10, strategy: str = "width"
) -> dict[str, float]:
    """Murphy's split of the Brier score; with K classes the K splits are added up."""
    f = np.asarray(f, dtype=float)
    if f.ndim == 1:
        return murphy(f, y, bins, strategy)
    parts = [
        murphy(f[:, k], np.asarray(y) == k, bins, strategy) for k in range(f.shape[1])
    ]
    return {name: float(sum(part[name] for part in parts)) for name in parts[0]}


def pav(f: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Isotonic recalibration: the best non-decreasing map from forecast to outcome."""
    from sklearn.isotonic import isotonic_regression

    order = np.lexsort((np.arange(len(f)), f))
    levels, first, counts = np.unique(f[order], return_index=True, return_counts=True)
    sums = np.add.reduceat(np.asarray(y, dtype=float)[order], first)
    fitted = isotonic_regression(sums / counts, sample_weight=counts.astype(float))
    return fitted[np.searchsorted(levels, f)]


def corp_brier(f: np.ndarray, y: np.ndarray) -> dict[str, float]:
    """The split without bins of Dimitriadis, Gneiting and Jordan (2021).

    ``brier = miscalibration - discrimination + uncertainty``, with isotonic regression in
    the place of the bins. Used to check that Murphy's split does not hang on the bins.
    """
    f = np.asarray(f, dtype=float)
    if f.ndim == 2:
        parts = [corp_brier(f[:, k], np.asarray(y) == k) for k in range(f.shape[1])]
        return {name: float(sum(part[name] for part in parts)) for name in parts[0]}
    y = np.asarray(y, dtype=float)
    refit, base = pav(f, y), y.mean()
    raw, best, flat = (np.mean((g - y) ** 2) for g in (f, refit, base))
    return {
        "miscalibration": float(raw - best),
        "discrimination": float(flat - best),
        "uncertainty": float(flat),
    }


# ---- recalibration ------------------------------------------------------------------------


def recalibrate_binary(f: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Cox's recalibration: fit y on logit(f) by logistic regression.

    Returns the intercept alpha, the slope beta, and the log loss after the repair. A
    calibrated forecast has alpha = 0 and beta = 1; beta < 1 means overconfident.
    """
    g = np.clip(np.asarray(f, dtype=float), CLIP, 1 - CLIP)
    x, y = logit(g), np.asarray(y, dtype=float)
    centre, scale = x.mean(), x.std()
    if scale < 1e-9:  # one forecast for everybody has no slope
        base = np.clip(y.mean(), CLIP, 1 - CLIP)
        loss = -(base * np.log(base) + (1 - base) * np.log1p(-base))
        return float(logit(base) - x.mean()), float("nan"), float(loss)
    z = np.column_stack([np.ones_like(x), (x - centre) / scale])
    # A whisper of a penalty keeps the slope finite when the classes separate perfectly.
    penalty = np.diag([0.0, 1e-8 * len(y)])
    w = np.array([logit(np.clip(y.mean(), 1e-6, 1 - 1e-6)), 0.0])

    def value(w: np.ndarray) -> float:
        eta = z @ w
        return float(np.logaddexp(0, eta).sum() - y @ eta + 0.5 * w @ penalty @ w)

    now = value(w)
    for _ in range(200):
        eta = z @ w
        mu = expit(eta)
        gradient = z.T @ (mu - y) + penalty @ w
        hessian = (z * (mu * (1 - mu))[:, None]).T @ z + penalty + 1e-12 * np.eye(2)
        step = np.linalg.solve(hessian, gradient)
        size = 1.0
        while size > 1e-8:
            new = value(w - size * step)
            if new <= now + 1e-12:
                break
            size /= 2
        w, change, now = w - size * step, now - new, new
        if abs(change) < 1e-10 * (1 + abs(now)):
            break
    slope = w[1] / scale
    loss = float(np.mean(np.logaddexp(0, z @ w) - y * (z @ w)))
    return float(w[0] - slope * centre), float(slope), loss


def recalibrate_classes(f: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """The same repair for K classes: P(k) proportional to exp(alpha_k + beta log f_k).

    One slope serves all the classes, so 1/beta is the temperature of temperature scaling.
    Returns the typical size (root mean square) of the alphas, which are centred on 0, the
    slope, and the log loss after the repair.
    """
    from scipy.optimize import minimize

    logs, y = np.log(clip_rows(f)), np.asarray(y, dtype=int)
    n, classes = logs.shape
    rows, hot = np.arange(n), one_hot(y, classes)

    def objective(w: np.ndarray) -> tuple[float, np.ndarray]:
        scores = w[:classes] + np.exp(w[classes]) * logs
        logp = log_softmax(scores, axis=1)
        gap = (np.exp(logp) - hot) / n
        slope_gradient = (gap * logs).sum() * np.exp(w[classes])
        ridge = 1e-8 * w[:classes]
        value = -logp[rows, y].mean() + 0.5e-8 * (w[:classes] ** 2).sum()
        return float(value), np.append(gap.sum(axis=0) + ridge, slope_gradient)

    fit = minimize(objective, np.zeros(classes + 1), jac=True, method="L-BFGS-B")
    alphas = fit.x[:classes] - fit.x[:classes].mean()
    size = float(np.sqrt(np.mean(alphas**2)))
    return size, float(np.exp(fit.x[classes])), float(fit.fun)


def recalibrate(f: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """Recalibration intercept, slope and repaired log loss, for two classes or more."""
    f = np.asarray(f)
    return recalibrate_binary(f, y) if f.ndim == 1 else recalibrate_classes(f, y)


def mincer_zarnowitz(f: np.ndarray, y: np.ndarray) -> tuple[float, float, float]:
    """The regression twin of recalibration: least squares of the outcome on the forecast.

    Returns the intercept, the slope and the root mean squared error after the repair.
    """
    f, y = np.asarray(f, dtype=float), np.asarray(y, dtype=float)
    spread = f.var()
    if spread < 1e-18:
        return float(y.mean() - f.mean()), float("nan"), float(y.std())
    slope = float(np.mean((f - f.mean()) * (y - y.mean())) / spread)
    alpha = float(y.mean() - slope * f.mean())
    return alpha, slope, float(np.sqrt(np.mean((y - alpha - slope * f) ** 2)))


# ---- expected calibration error ---------------------------------------------------------------


def top_label(f: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Confidence in the favourite class and whether it was right; binary: f and y."""
    f = np.asarray(f, dtype=float)
    if f.ndim == 1:
        return f, np.asarray(y, dtype=float)
    best = f.argmax(axis=1)
    return f[np.arange(len(f)), best], (best == np.asarray(y)).astype(float)


def ece(f: np.ndarray, y: np.ndarray, bins: int = 10, strategy: str = "width") -> float:
    """Expected calibration error: the average gap between forecast and outcome per bin."""
    curve = reliability_curve(*top_label(f, y), bins, strategy)
    gap = np.abs(curve["forecast"] - curve["outcome"])
    return float((curve["count"] * gap).sum() / curve["count"].sum())


# ---- ranking ----------------------------------------------------------------------------------


def roc_auc(f: np.ndarray, y: np.ndarray) -> float:
    """The chance that a random positive outranks a random negative; ties count half.

    With K classes: the mean over the classes of one against the rest.
    """
    f, y = np.asarray(f, dtype=float), np.asarray(y)
    if f.ndim == 2:
        return float(np.mean([roc_auc(f[:, k], y == k) for k in range(f.shape[1])]))
    positive = np.asarray(y).astype(bool)
    n1, n0 = positive.sum(), (~positive).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    ranks = rankdata(f)
    return float((ranks[positive].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def pr_auc(f: np.ndarray, y: np.ndarray) -> float:
    """Average precision; with K classes the mean of one against the rest."""
    from sklearn.metrics import average_precision_score

    f, y = np.asarray(f, dtype=float), np.asarray(y)
    if f.ndim == 2:
        return float(np.mean([pr_auc(f[:, k], y == k) for k in range(f.shape[1])]))
    if not 0 < np.sum(y) < len(y):
        return float("nan")
    return float(average_precision_score(np.asarray(y).astype(int), f))


# ---- the full scorecards -----------------------------------------------------------------------


def score_classification(
    f: np.ndarray, y: np.ndarray, base: np.ndarray, truth: np.ndarray | None = None
) -> dict[str, float]:
    """Every classification metric of one set of forecasts.

    ``base`` holds the class shares of the *training* rows, repeated for every row or as one
    row: the reference forecast of the skill scores. When ``truth``, the true probabilities,
    is known, the log loss and the Brier score are also given free of the luck in y.
    """
    f, y = np.asarray(f, dtype=float), np.asarray(y, dtype=int)
    base = np.broadcast_to(np.asarray(base, dtype=float), f.shape)
    alpha, beta, repaired = recalibrate(f, y)
    split = brier_decomposition(f, y)
    out = {
        "log_loss": log_loss(f, y),
        "brier": brier(f, y),
        "log_loss_repaired": repaired,
        "alpha": alpha,
        "beta": beta,
        **split,
        "ece_width": ece(f, y, strategy="width"),
        "ece_count": ece(f, y, strategy="count"),
        "auc": roc_auc(f, y),
        "pr_auc": pr_auc(f, y),
        "accuracy": float(np.mean(as_matrix(f).argmax(axis=1) == y)),
    }
    out["log_skill"] = skill(out["log_loss"], log_loss(base, y))
    out["brier_skill"] = skill(out["brier"], brier(base, y))
    if truth is not None:
        out["log_loss_exact"] = expected_log_loss(f, truth)
        out["brier_exact"] = expected_brier(f, truth)
    return out


def score_regression(
    f: np.ndarray, sd: np.ndarray, y: np.ndarray, base: np.ndarray, edges: np.ndarray
) -> dict[str, float]:
    """Every regression metric of one set of normal forecasts with mean f and spread sd.

    ``base`` is the mean of the *training* outcomes, one number or one per row. ``edges``
    cut the training outcomes into ordered bands for the ranked probability score.
    """
    f, y = np.asarray(f, dtype=float), np.asarray(y, dtype=float)
    sd, base = np.broadcast_to(sd, f.shape), np.broadcast_to(base, f.shape)
    alpha, beta, repaired = mincer_zarnowitz(f, y)
    split = murphy(f, y, strategy="count")
    squared = float(np.mean((f - y) ** 2))
    return {
        "log_score": gaussian_log_score(f, sd, y),
        "crps": crps_gaussian(f, sd, y),
        "rps": rps_gaussian(f, sd, y, edges),
        "mse": squared,
        "rmse": float(np.sqrt(squared)),
        "rmse_repaired": repaired,
        "mae": float(np.mean(np.abs(f - y))),
        "r2": skill(squared, float(np.mean((base - y) ** 2))),
        "alpha": alpha,
        "beta": beta,
        **split,
        "coverage80": float(np.mean(np.abs(y - f) <= norm.ppf(0.9) * sd)),
    }
