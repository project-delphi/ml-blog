"""How often a test detects a difference, measured by drawing from real clusters.

A test's power is the share of samples in which it rejects. With real data
there is no generating model to simulate from, so the samples are draws of
``m`` rows from each cluster. Drawing both samples from one cluster, where
there is nothing to find, measures how often the test rejects anyway.
"""

import numpy as np
import pandas as pd
from joblib import Parallel, delayed


def _one(tests, first, second, same, m, seed, alpha):
    rng = np.random.default_rng(seed)
    if same:
        rows = rng.choice(len(first), 2 * m, replace=False)
        A, B = first[rows[:m]], first[rows[m:]]
    else:
        A = first[rng.choice(len(first), m, replace=False)]
        B = second[rng.choice(len(second), m, replace=False)]
    return {name: f(A, B, seed) <= alpha for name, f in tests.items()}


def rejection_rates(
    tests: dict,
    first,
    second=None,
    m: int = 200,
    draws: int = 200,
    seed: int = 0,
    alpha: float = 0.05,
) -> pd.Series:
    """Share of ``draws`` samples in which each test rejects at ``alpha``.

    Each sample is ``m`` rows from ``first`` and ``m`` from ``second``. With
    ``second`` left out, both come from ``first`` without overlap, so every
    rejection is a false one. ``tests`` maps a name to ``f(A, B, seed) -> p``.
    Draw ``i`` uses seed ``seed + i``; draws run in parallel.
    """
    first = np.asarray(first, float)
    same = second is None
    second = first if same else np.asarray(second, float)
    hits = Parallel(n_jobs=-1)(
        delayed(_one)(tests, first, second, same, m, seed + i, alpha)
        for i in range(draws)
    )
    return pd.DataFrame(hits).mean()
