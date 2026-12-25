"""Part 7: speech as whole numbers. Residual vector quantisation and one prediction.

The codebooks and logits are constructed, small enough to work by hand. The JavaScript
twin is ``widgets/codekit.js``.
"""

from __future__ import annotations

import math

import numpy as np

#: Two codebooks of four two-number entries. The second describes what the first leaves over.
BOOKS = [
    np.array([[-0.6, -0.4], [0.5, -0.6], [-0.3, 0.6], [0.6, 0.4]]),
    np.array([[-0.2, -0.2], [0.25, -0.15], [-0.15, 0.25], [0.2, 0.2]]),
]
START_Z = (0.4, 0.7)
START_LOGITS = (2.0, 1.0, 0.1)
PCM_RATE = 24_000 * 16
PRESETS = {
    "qwen": {"fps": 12.5, "books": 16, "entries": 2048},
    "encodec": {"fps": 75, "books": 8, "entries": 1024},
}


def nearest(v: np.ndarray, book: np.ndarray) -> int:
    """Index of the closest entry (the first one, on a tie)."""
    return int(np.argmin(np.round(((book - v) ** 2).sum(axis=1), 12)))


def rvq(z: tuple[float, float] | np.ndarray, stages: int = 2) -> dict:
    """Code a point, then code what is left over, ``stages`` times."""
    residual = np.asarray(z, dtype=float)
    recon = np.zeros(2)
    codes: list[int] = []
    errors: list[float] = []
    for s in range(stages):
        k = nearest(residual, BOOKS[s])
        residual = residual - BOOKS[s][k]
        recon = recon + BOOKS[s][k]
        codes.append(k)
        errors.append(float(np.hypot(*residual)))
    return {
        "codes": codes,
        "recon": recon.tolist(),
        "residual": residual.tolist(),
        "errors": errors,
    }


def bitrate(fps: float, books: int, entries: int) -> float:
    """Bits a second: frames a second × codebooks × bits for one code."""
    return fps * books * math.log2(entries)


def softmax(logits: tuple[float, ...] | list[float], tau: float = 1.0) -> list[float]:
    """Probabilities from scores, at temperature ``tau``."""
    x = np.asarray(logits, dtype=float) / tau
    e = np.exp(x - x.max())
    return (e / e.sum()).tolist()


def cross_entropy(p: list[float], k: int) -> float:
    """The charge, in nats, for giving probability ``p[k]`` to the true code."""
    return -math.log(p[k])
