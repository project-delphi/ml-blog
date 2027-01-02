"""The spread of a forecast, taken from the errors made before it.

Both functions return, for position i, the root mean square of errors that come
before i. Nothing at or after i goes in, so the spread of a forecast never uses its
own outcome. Positions before ``first`` are NaN: too few errors to go by.
"""

from __future__ import annotations

import numpy as np


def expanding_rms(errors: np.ndarray, first: int) -> np.ndarray:
    """Root mean square of all earlier errors: errors[0 .. i-1]."""
    if first < 1:
        raise ValueError("first must be at least 1: position 0 has no earlier error")
    squares = np.asarray(errors, float) ** 2
    out = np.full(len(squares), np.nan)
    at = np.arange(first, len(squares))
    out[first:] = np.sqrt(np.cumsum(squares)[at - 1] / at)
    return out


def rolling_rms(errors: np.ndarray, window: int, first: int) -> np.ndarray:
    """Root mean square of the last ``window`` earlier errors: errors[i-window .. i-1]."""
    if first < 1 or window < 1:
        raise ValueError("first and window must be at least 1")
    squares = np.asarray(errors, float) ** 2
    total = np.concatenate([[0.0], np.cumsum(squares)])
    out = np.full(len(squares), np.nan)
    at = np.arange(first, len(squares))
    low = np.maximum(0, at - window)
    out[first:] = np.sqrt((total[at] - total[low]) / (at - low))
    return out
