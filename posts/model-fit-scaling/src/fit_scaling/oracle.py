"""Worlds whose best possible forecast is known, and columns that are known to be useless.

``LinearWorld`` has 4,000 relevant features of falling importance. The best scores that any
model could reach from the first p of them are computed exactly, by quadrature.
``BumpWorld`` is the curved version. ``Twin`` keeps the features of a real data set and
redraws the labels from a fitted model, so real covariates get a known best score as well.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
from scipy.signal import lfilter
from scipy.special import expit, xlog1py, xlogy

NODES, WEIGHTS = np.polynomial.hermite_e.hermegauss(80)
WEIGHTS = (
    WEIGHTS / WEIGHTS.sum()
)  # E[g(Z)] = WEIGHTS @ g(NODES) for a standard normal Z


# ---- scores of the best forecast -----------------------------------------------------------


def entropy(chance: np.ndarray) -> np.ndarray:
    """Expected log loss, in nats, of a forecast that states the true chance."""
    return -xlogy(chance, chance) - xlog1py(1 - chance, -chance)


def best_binary(seen: float, unseen: float) -> dict[str, float]:
    """The best scores when the log-odds are a seen plus an unseen normal part.

    ``seen`` and ``unseen`` are the variances of the two parts. The best forecast averages
    the chance over the part it cannot see.
    """
    score = np.sqrt(seen) * NODES
    chance = expit(score[:, None] + np.sqrt(unseen) * NODES) @ WEIGHTS
    # Quadrature is exact for smooth curves only. The area under the curve and the accuracy
    # have corners in them, so they get a fine grid.
    t = np.linspace(-8, 8, 4001)
    mass = np.exp(-(t**2) / 2)
    mass /= mass.sum()
    fine = expit((np.sqrt(seen) * t)[:, None] + np.sqrt(unseen) * NODES) @ WEIGHTS
    ones, zeros = mass * fine, mass * (1 - fine)
    below = np.cumsum(zeros) - zeros / 2
    return {
        "log_loss": float(WEIGHTS @ entropy(chance)),
        "brier": float(WEIGHTS @ (chance * (1 - chance))),
        "auc": float(ones @ below / (ones.sum() * zeros.sum())) if seen > 0 else 0.5,
        "accuracy": float(mass @ np.maximum(fine, 1 - fine)),
    }


def best_linear(seen: float, noise: float) -> dict[str, float]:
    """The best scores of a normal forecast when a variance of ``noise`` is out of reach."""
    sd = np.sqrt(noise)
    return {
        "mse": float(noise),
        "rmse": float(sd),
        "mae": float(sd * np.sqrt(2 / np.pi)),
        "crps": float(sd / np.sqrt(np.pi)),
        "log_score": float(0.5 * np.log(2 * np.pi * np.e * noise)),
        "r2": float(seen / (seen + noise)),
    }


# ---- worlds ------------------------------------------------------------------------------------


class LinearWorld:
    """Normal features in a chain, with coefficients strength / j.

    Neighbouring features have correlation ``rho``. The outcome is either yes or no, with
    log-odds ``x @ beta``, or a number equal to ``x @ beta`` plus normal noise.
    """

    def __init__(
        self,
        task: str = "binary",
        size: int = 4000,
        strength: float = 0.8,
        rho: float = 0.5,
        noise: float = 1.0,
    ):
        self.task, self.size, self.rho, self.noise = task, size, rho, noise
        self.beta = strength / np.arange(1, size + 1)
        # pull[l]: what feature l adds, together with the later features it foretells.
        self.pull = lfilter([1.0], [1.0, -rho], self.beta[::-1])[::-1]
        fresh = self.pull**2 * (1 - rho**2)
        fresh[0] = self.pull[0] ** 2
        # unseen[p]: the variance of the score that the first p features leave open.
        self.unseen = np.append(np.cumsum(fresh[::-1])[::-1], 0.0)

    def features(self, n: int, rng: np.random.Generator) -> np.ndarray:
        """Draw n rows of all the relevant features."""
        z = rng.standard_normal((n, self.size))
        z[:, 1:] *= np.sqrt(1 - self.rho**2)
        return lfilter([1.0], [1.0, -self.rho], z, axis=1)

    def score(self, x: np.ndarray) -> np.ndarray:
        """The best guess of ``x @ beta`` from the first columns of x."""
        p = x.shape[1]
        return x[:, : p - 1] @ self.beta[: p - 1] + x[:, p - 1] * self.pull[p - 1]

    def seen(self, p: int) -> float:
        """Variance of that best guess."""
        return float(self.unseen[0] - self.unseen[p])

    def forecast(self, x: np.ndarray) -> np.ndarray:
        """The best forecast from the first columns of x: a chance or a mean."""
        score = self.score(x)
        if self.task == "regression":
            return score
        spread = np.sqrt(self.unseen[x.shape[1]])
        return expit(score[:, None] + spread * NODES) @ WEIGHTS

    def outcomes(
        self, x: np.ndarray, rng: np.random.Generator
    ) -> tuple[np.ndarray, np.ndarray]:
        """Outcomes for rows of all the features, and the truth they were drawn from."""
        score = x @ self.beta
        if self.task == "regression":
            return score + np.sqrt(self.noise) * rng.standard_normal(len(x)), score
        chance = expit(score)
        return (rng.random(len(x)) < chance).astype(int), chance

    def best(self, p: int) -> dict[str, float]:
        """The best scores that the first p features allow."""
        if self.task == "regression":
            return best_linear(self.seen(p), self.noise + self.unseen[p])
        return best_binary(self.seen(p), float(self.unseen[p]))

    def covariance(self, p: int) -> np.ndarray:
        """Correlations of the first p features."""
        steps = np.abs(np.subtract.outer(np.arange(p), np.arange(p)))
        return self.rho**steps


class BumpWorld:
    """Five relevant features and a chance made of 20 radial bumps.

    No linear model can follow it. The best scores average over 200,000 draws, which pins
    them down to about 0.0005.
    """

    task = "binary"

    def __init__(
        self, relevant: int = 5, bumps: int = 20, width: float = 1.0, scale=2.5
    ):
        rng = np.random.default_rng(20260101)
        self.relevant, self.width = relevant, width
        self.centres = rng.standard_normal((bumps, relevant))
        self.heights = rng.choice([-1.0, 1.0], bumps) * rng.uniform(0.5, 1.5, bumps)
        self.shift, self.scale = 0.0, 1.0
        raw = self.score(rng.standard_normal((200_000, relevant)))
        self.shift, self.scale = float(raw.mean()), float(scale / raw.std())
        chance = expit(self.score(rng.standard_normal((200_000, relevant))))
        self._best = {
            "log_loss": float(entropy(chance).mean()),
            "brier": float((chance * (1 - chance)).mean()),
            "accuracy": float(np.maximum(chance, 1 - chance).mean()),
        }

    def score(self, x: np.ndarray) -> np.ndarray:
        """Log-odds from the relevant features."""
        total = np.zeros(len(x))
        for centre, height in zip(self.centres, self.heights, strict=True):
            far = ((x - centre) ** 2).sum(axis=1)
            total += height * np.exp(-far / (2 * self.width**2))
        return self.scale * (total - self.shift)

    def features(self, n: int, rng: np.random.Generator) -> np.ndarray:
        """Draw n rows of the relevant features."""
        return rng.standard_normal((n, self.relevant))

    def outcomes(
        self, x: np.ndarray, rng: np.random.Generator
    ) -> tuple[np.ndarray, np.ndarray]:
        """Outcomes for given rows, and the chances they were drawn from."""
        chance = expit(self.score(x))
        return (rng.random(len(x)) < chance).astype(int), chance

    def best(self, p: int) -> dict[str, float]:
        """The best scores; known only when all the relevant features are in the model."""
        return dict(self._best) if p >= self.relevant else {}


@dataclass
class Twin:
    """Real features with outcomes redrawn from a teacher that was fitted on other rows.

    ``teacher`` maps the base features to a chance, a row of chances, or a mean; ``sd`` is
    the noise of a regression twin. Everything but the teacher's features is then useless,
    and the teacher's own forecast is the best one there is.
    """

    task: str
    teacher: Callable[[np.ndarray], np.ndarray]
    sd: float = 0.0

    def outcomes(
        self, base: np.ndarray, rng: np.random.Generator
    ) -> tuple[np.ndarray, np.ndarray]:
        """New outcomes for the rows whose base features are given, and the truth."""
        truth = self.teacher(base)
        if self.task == "regression":
            return truth + self.sd * rng.standard_normal(len(base)), truth
        if truth.ndim == 1:
            return (rng.random(len(base)) < truth).astype(int), truth
        steps = truth.cumsum(axis=1)
        steps[:, -1] = 1.0
        return (rng.random(len(base))[:, None] > steps).sum(axis=1), truth

    def best(self, truth: np.ndarray) -> dict[str, float]:
        """The best scores on the rows whose truth is given."""
        if self.task == "regression":
            return best_linear(float(truth.var()), self.sd**2)
        if truth.ndim == 1:
            return {
                "log_loss": float(entropy(truth).mean()),
                "brier": float((truth * (1 - truth)).mean()),
                "accuracy": float(np.maximum(truth, 1 - truth).mean()),
            }
        return {
            "log_loss": float(-xlogy(truth, truth).sum(axis=1).mean()),
            "brier": float((truth * (1 - truth)).sum(axis=1).mean()),
            "accuracy": float(truth.max(axis=1).mean()),
        }


# ---- columns that carry nothing ------------------------------------------------------------------


def knockoffs(
    x: np.ndarray, covariance: np.ndarray, copies: int, rng: np.random.Generator
) -> np.ndarray:
    """Imitations of normal features that say nothing more about the outcome.

    Every copy has the same correlations as the originals and is correlated with them, but
    given the originals it is independent of the outcome (Candès et al. 2018; for several
    copies Gimenez and Zou 2019). Returns n rows of copy 1 of every feature, then copy 2...
    """
    n, q = x.shape
    gap = 0.999 * np.linalg.eigvalsh(covariance)[0]
    pull = gap * np.linalg.solve(covariance, x.T).T
    spread = gap * np.eye(q) - gap**2 * np.linalg.inv(covariance)
    root = np.linalg.cholesky(spread + 1e-12 * np.eye(q))
    shared = x - pull + rng.standard_normal((n, q)) @ root.T
    own = np.sqrt(gap) * rng.standard_normal((n, copies, q))
    return (shared[:, None, :] + own).reshape(n, copies * q)


def noise_columns(
    kind: str,
    x: np.ndarray,
    size: int,
    rng: np.random.Generator,
    covariance: np.ndarray | None = None,
) -> np.ndarray:
    """``size`` useless columns for the rows of x, the base features.

    "gaussian" and "uniform" columns are independent draws with mean 0 and variance 1.
    "permuted" columns are base features with their rows shuffled, each in its own order.
    "knockoff" columns are the imitations above.
    """
    n, q = x.shape
    if kind == "gaussian":
        return rng.standard_normal((n, size))
    if kind == "uniform":
        return rng.uniform(-np.sqrt(3), np.sqrt(3), (n, size))
    if kind == "permuted":
        order = rng.random((n, size)).argsort(axis=0)
        return np.take_along_axis(x[:, np.arange(size) % q], order, axis=0)
    if kind == "knockoff":
        if covariance is None:
            raise ValueError("knockoffs need the covariance of the base features")
        return knockoffs(x, covariance, -(-size // q), rng)[:, :size]
    raise ValueError(f"unknown kind of noise: {kind}")
