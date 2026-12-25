"""Part 8: from noise to a target in small steps. A flow-matching toy in two dimensions.

Each "text" has two right answers, small Gaussian clouds. Noise ``z`` is standard normal,
the path is ``m_t = (1 - t) z + t a``, and the regression target for a pair is ``a - z``.
The velocity a perfectly trained network would give at ``(m, t)`` is the mean of ``a - z``
over all pairs that pass through ``m`` at time ``t``; for Gaussian clouds it has a closed
form, written out in :func:`velocity`. The JavaScript twin is ``widgets/flowkit.js``.
"""

from __future__ import annotations

import numpy as np

SPREAD = 0.15
TARGETS: dict[str, dict] = {
    "A": {
        "modes": np.array([[1.5, 1.0], [1.5, -1.0]]),
        "weights": np.array([0.5, 0.5]),
    },
    "B": {
        "modes": np.array([[-1.5, 0.6], [-0.4, -1.4]]),
        "weights": np.array([0.5, 0.5]),
    },
}


def velocity(m: np.ndarray, t: float, cond: str) -> np.ndarray:
    """E[a - z | m_t = m]: the best velocity at point ``m`` and time ``t`` for one text."""
    modes, weights = TARGETS[cond]["modes"], TARGETS[cond]["weights"]
    s2 = (1 - t) ** 2 + (t * SPREAD) ** 2
    k = (t * SPREAD**2 - (1 - t)) / s2
    logw = np.log(weights) - ((m - t * modes) ** 2).sum(axis=1) / (2 * s2)
    w = np.exp(logw - logw.max())
    w = w / w.sum()
    return (w[:, None] * (modes + k * (m - t * modes))).sum(axis=0)


def euler(z: np.ndarray, steps: int, cond: str) -> np.ndarray:
    """Euler's method from t = 0 to t = 1 in ``steps`` equal steps; every position on the way."""
    path = [np.asarray(z, dtype=float)]
    for i in range(steps):
        path.append(path[-1] + velocity(path[-1], i / steps, cond) / steps)
    return np.array(path)


def target_stats(cond: str) -> dict:
    """Mean and covariance (xx, xy, yy) of everything that counts as right for a text."""
    modes, weights = TARGETS[cond]["modes"], TARGETS[cond]["weights"]
    mean = (weights[:, None] * modes).sum(axis=0)
    d = modes - mean
    cov = SPREAD**2 * np.eye(2) + (
        weights[:, None, None] * d[:, :, None] * d[:, None, :]
    ).sum(axis=0)
    return {"mean": mean.tolist(), "cov": [cov[0, 0], cov[0, 1], cov[1, 1]]}


def monte_carlo_velocity(
    m: np.ndarray,
    t: float,
    cond: str,
    n: int = 400_000,
    width: float = 0.06,
    seed: int = 7,
) -> tuple[np.ndarray, int]:
    """Check :func:`velocity` the slow way: average ``a - z`` over simulated pairs near ``m``."""
    rng = np.random.default_rng(seed)
    modes, weights = TARGETS[cond]["modes"], TARGETS[cond]["weights"]
    z = rng.standard_normal((n, 2))
    a = modes[
        rng.choice(len(weights), size=n, p=weights)
    ] + SPREAD * rng.standard_normal((n, 2))
    at = (1 - t) * z + t * a
    keep = np.hypot(*(at - m).T) < width
    return (a - z)[keep].mean(axis=0), int(keep.sum())
