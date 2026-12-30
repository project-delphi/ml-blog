"""What large-sample theory predicts for unpenalised and ridge fits on normal features.

Two regimes are covered. For squared error the formulas hold for every penalty and on both
sides of p = n. For two classes the maximum likelihood fit is described by three numbers
(Sur and Candès 2019) until the classes can be separated, which happens at a computable
share of features (Candès and Sur 2020).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize_scalar, root
from scipy.special import expit
from scipy.stats import norm

from .oracle import NODES, WEIGHTS, LinearWorld

DATASETS = ("synth-logit", "synth-linear")


def linear_theory(
    variances: np.ndarray, weights: np.ndarray, noise: float, n: int, lam: float = 0.0
) -> dict[str, float]:
    """Test error and recalibration slope of ridge (lam > 0) or least squares (lam = 0).

    ``variances`` are the eigenvalues of the features' covariance and ``weights`` the true
    coefficients in that basis. ``noise`` is the variance the features cannot explain. ``n``
    counts the rows after one is spent on the intercept.
    """
    s, b2 = np.asarray(variances, dtype=float), np.asarray(weights, dtype=float) ** 2
    signal = float(s @ b2)

    def slack(log_k: float) -> float:
        k = np.exp(log_k)
        return float((s / (s + k)).sum() + lam / k - n)

    if lam == 0 and len(s) <= n:
        k = 0.0
    else:
        k = float(np.exp(brentq(slack, -40, 40)))
    kept = s / (s + k)
    share = float((kept**2).sum() / n)
    if share >= 1:
        return {"mse": float("inf"), "slope": 0.0}
    mse = float(((1 - kept) ** 2 * s @ b2 + noise) / (1 - share))
    along = float((s * kept) @ b2)  # covariance of the forecast with the outcome
    spread = mse - (signal + noise) + 2 * along  # variance of the forecast
    return {"mse": mse, "slope": along / spread if spread > 0 else float("nan")}


def _link(score: np.ndarray, unseen: float) -> np.ndarray:
    """Chance of class 1 given the seen score, averaged over the unseen part."""
    return expit(np.asarray(score)[..., None] + np.sqrt(unseen) * NODES) @ WEIGHTS


def separation_share(seen: float, unseen: float = 0.0) -> float:
    """The share p/n beyond which a random training set can be separated perfectly."""
    v = np.linspace(-9, 9, 3001)
    mass = 2 * _link(np.sqrt(seen) * v, unseen) * norm.pdf(v) * (v[1] - v[0])

    def cost(t: float) -> float:
        a = t * v
        return float(mass @ ((1 + a**2) * norm.cdf(a) + a * norm.pdf(a)))

    return float(minimize_scalar(cost, bounds=(-20, 0), method="bounded").fun)


def _prox(z: np.ndarray, lam: float) -> np.ndarray:
    """Solve u + lam * expit(u) = z."""
    u = np.where(z > 0, np.maximum(z - lam, 0), z)
    for _ in range(60):
        s = expit(u)
        step = (u + lam * s - z) / (1 + lam * s * (1 - s))
        u = u - step
        if np.max(np.abs(step)) < 1e-12:
            break
    return u


def logistic_theory(
    share: float, seen: float, unseen: float = 0.0, start: np.ndarray | None = None
) -> dict[str, float | np.ndarray]:
    """What maximum likelihood does with p = share * n normal features.

    The fitted score on a new row behaves like ``scale`` times the true score plus normal
    noise of standard deviation ``noise_sd``. Returns both, the log loss, the recalibration
    slope and the area under the curve that follow, and the raw solution, which is the best
    starting point for the next, slightly larger share.
    """
    gamma = np.sqrt(seen)
    z1, z2 = np.meshgrid(NODES, NODES, indexing="ij")
    w = np.outer(WEIGHTS, WEIGHTS)
    q1 = gamma * z1
    truth = _link(q1, unseen)

    def equations(x: np.ndarray) -> np.ndarray:
        scale, noise_sd, lam = x[0], np.exp(x[1]), np.exp(x[2])
        q2 = -scale * q1 + noise_sd * z2
        u = expit(_prox(q2, lam))
        curve = u * (1 - u)
        return np.array(
            [
                (2 * w * truth * (lam * u) ** 2).sum() / (share * noise_sd**2) - 1,
                (w * truth * z1 * lam * u).sum(),
                (2 * w * truth / (1 + lam * curve)).sum() - 1 + share,
            ]
        )

    if start is None:
        start = np.array([1.0, np.log(2.5 * np.sqrt(share)), np.log(4 * share)])
    found = root(equations, start, method="hybr", tol=1e-10)
    if not found.success or np.abs(found.fun).max() > 1e-6:
        return {"scale": float("nan"), "raw": start}
    scale, noise_sd = float(found.x[0]), float(np.exp(found.x[1]))
    score = scale * q1 + noise_sd * z2
    loss = (w * (np.logaddexp(0, score) - truth * score)).sum()
    slope = brentq(lambda b: (w * (truth - expit(b * score)) * score).sum(), 1e-9, 10)
    return {
        "scale": scale,
        "noise_sd": noise_sd,
        "log_loss": float(loss),
        "brier": float((w * ((expit(score) - truth) ** 2 + truth * (1 - truth))).sum()),
        "slope": float(slope),
        "auc": _auc(gamma, unseen, scale, noise_sd),
        "raw": found.x,
    }


def _auc(gamma: float, unseen: float, scale: float, noise_sd: float) -> float:
    """Chance that a random yes gets a higher fitted score than a random no."""
    spread = np.hypot(scale * gamma, noise_sd)
    t = np.linspace(-8, 8, 2001)
    mass = norm.pdf(t) * (t[1] - t[0])
    # Given the fitted score, the true score is normal with these moments.
    along = scale * gamma**2 / spread
    rest = max(gamma**2 - along**2, 0.0)
    ones = mass * _link(along * t, rest + unseen)
    zeros = mass - ones
    below = np.cumsum(zeros) - zeros / 2
    return float(ones @ below / (ones.sum() * zeros.sum()))


def logistic_curve(
    shares: np.ndarray, seen: float, unseen: float = 0.0
) -> list[dict[str, float]]:
    """``logistic_theory`` along increasing shares, each started from the one before."""
    out, start = [], None
    for share in shares:
        found = logistic_theory(float(share), seen, unseen, start)
        start = found.pop("raw") if np.isfinite(found["scale"]) else start
        found.pop("raw", None)
        out.append({"share": float(share), **found})
    return out


def along_path(
    world: LinearWorld, ps: Sequence[int], n: int, base: int | None = None
) -> pd.DataFrame:
    """Theory for an unpenalised fit at every size of a path, indexed by p.

    Without ``base`` the first p relevant features enter ("signal only"). With it the first
    ``base`` of them stay, and the rest of the p columns are independent noise. Sizes at
    which a logistic regression separates its training rows are left out.
    """
    rows, start = {}, None
    for p in ps:
        k = p if base is None else base
        seen, unseen = world.seen(k), float(world.unseen[k])
        if world.task == "regression":
            # The best weights on the first k features; the last one also speaks for the
            # features behind it.
            weights = np.append(world.beta[: k - 1], world.pull[k - 1])
            variances, axes = np.linalg.eigh(world.covariance(k))
            weights = np.append(axes.T @ weights, np.zeros(p - k))
            variances = np.append(variances, np.ones(p - k))
            noise = world.noise + unseen
            rows[p] = linear_theory(variances, weights, noise, n - 1)
            continue
        if p / n >= separation_share(seen, unseen) - 0.02:
            break
        found = logistic_theory(p / n, seen, unseen, start)
        start = found.pop("raw")
        rows[p] = found
    return pd.DataFrame(rows).T


def table(dataset: str, n: int = 1000, base: int = 10) -> pd.DataFrame:
    """Theory for both paths of a synthetic data set, at sizes that draw a smooth line."""
    binary = dataset == "synth-logit"
    world = LinearWorld("binary" if binary else "regression")
    ps = [base, *np.geomspace(1, (0.38 if binary else 1.1) * n, 50)]
    if not binary:
        gaps = np.array([0.004, 0.008, 0.015, 0.03, 0.06]) * n
        ps += [*(n - gaps), *(n + gaps), 1.3 * n, 1.6 * n, 2 * n, 3 * n, 4 * n]
    ps = [int(p) for p in np.unique(np.round(ps)) if p <= world.size]
    paths = {
        "signal": along_path(world, ps, n),
        "noise": along_path(world, [p for p in ps if p >= base], n, base),
    }
    return (
        pd.concat(paths, names=["path", "p"])
        .astype(float)
        .reset_index()
        .replace([np.inf, -np.inf], np.nan)
    )
