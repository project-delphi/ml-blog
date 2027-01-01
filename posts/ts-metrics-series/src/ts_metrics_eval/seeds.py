"""Deterministic random numbers: every draw is seeded by its own name.

A seed that comes from a name, not from a counter, gives the same numbers whatever
else ran before it. So one experiment can be rerun alone and still match the stored
results.
"""

from __future__ import annotations

import hashlib

import numpy as np

# Changing this string changes every random number in the series.
BASE = "ts-metrics-series/v1"


def seed_for(*names: object) -> int:
    """Return a 64-bit seed made from the names, stable between runs and machines."""
    text = "/".join([BASE, *(str(n) for n in names)])
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")


def rng(*names: object) -> np.random.Generator:
    """Return a generator whose stream depends only on the names."""
    return np.random.default_rng(seed_for(*names))
