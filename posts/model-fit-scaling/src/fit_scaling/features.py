"""The three ways a model can grow, and the preparation that every fold redoes.

Anything learnt from data (means, spreads, principal components) is learnt by ``Prepare``
from the training rows it is given. No function here ever sees training and test rows
together.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

PATHS = {
    "signal": "real features only, best first",
    "noise": "a fixed base of real features, then noise",
    "interleaved": "one real feature, one noise column, and so on",
}


def mix(path: str, p: int, base: int) -> tuple[int, int]:
    """How many real and how many noise columns the first p features of a path hold."""
    if path == "signal":
        return p, 0
    if path == "noise":
        return min(p, base), max(p - base, 0)
    if path == "interleaved":
        return (p + 1) // 2, p // 2
    raise ValueError(f"unknown path: {path}")


class Prepare:
    """Centre and scale columns, or turn them into principal components, by training rows."""

    def __init__(self, components: int | None = None):
        self.components = components

    def fit(self, x: np.ndarray) -> Prepare:
        """Learn the preparation from training rows."""
        x = np.asarray(x, dtype=float)
        self.mean = x.mean(axis=0)
        if self.components is None:
            # A constant column can have a spread of 1e-17, so compare the values instead.
            constant = (x == x[:1]).all(axis=0)
            self.spread = np.where(constant, 1.0, x.std(axis=0))
            self.turn = None
        else:
            centred = x - self.mean
            self.spread = float(np.sqrt((centred**2).mean()))
            _, _, axes = np.linalg.svd(centred / self.spread, full_matrices=False)
            self.turn = axes[: self.components].T
        return self

    def transform(self, x: np.ndarray) -> np.ndarray:
        """Apply it to any rows."""
        z = (np.asarray(x, dtype=float) - self.mean) / self.spread
        return z if self.turn is None else z @ self.turn


def out_of_fold(
    fit: Callable[[np.ndarray, np.ndarray, int], Callable],
    x: np.ndarray,
    y: np.ndarray,
    splits: list,
    prepare: Callable[[], Prepare] = Prepare,
) -> list:
    """Forecasts for every scored block, each from a model that never saw it.

    ``fit(x, y, fold)`` returns a function from features to forecasts. The preparation is
    learnt again in every fold, from that fold's training rows.
    """
    out = []
    for fold, (train, test) in enumerate(splits):
        ready = prepare().fit(x[train])
        predict = fit(ready.transform(x[train]), y[train], fold)
        out.append(predict(ready.transform(x[test])))
    return out
