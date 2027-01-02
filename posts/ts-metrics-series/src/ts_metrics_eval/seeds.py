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


def mulberry32(seed: int):
    """A small generator that gives the same numbers here and in the widgets.

    NumPy's generators cannot be reproduced in a browser, and a count that the
    page prints has to match the one its widget computes. This is the 32-bit
    ``mulberry32``; ``widgets/metrics.js`` has the same lines. Returns a function
    that draws one number in [0, 1).
    """
    mask = 0xFFFFFFFF
    state = seed & mask

    def draw() -> float:
        nonlocal state
        state = (state + 0x6D2B79F5) & mask
        t = state
        t = ((t ^ (t >> 15)) * (t | 1)) & mask
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & mask)) & mask
        return ((t ^ (t >> 14)) & mask) / 4294967296

    return draw
