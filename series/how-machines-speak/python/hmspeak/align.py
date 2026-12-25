"""Part 5: which sound does a frame belong to? Durations, an alignment matrix, attention.

Every number is constructed, small enough to multiply by hand. The JavaScript twin is
``widgets/alignkit.js``; ``runs/refs.py`` writes the reference both are checked against.
"""

from __future__ import annotations

import numpy as np

TOKENS: tuple[str, ...] = ("m", "a", "s")
#: Constructed: one row of two numbers for each sound.
E = np.array([[0.2, 0.8], [0.9, 0.5], [0.4, 0.1]])
START: tuple[int, ...] = (2, 3, 1)
HOPS: dict[str, dict[str, int]] = {
    "toy": {"hop": 240, "fs": 24000},
    "lj": {"hop": 256, "fs": 22050},
}
#: Constructed attention patterns: six frames by three sounds, each row sums to 1.
SOFT: dict[str, np.ndarray] = {
    "clean": np.array(
        [
            [0.9, 0.1, 0],
            [0.7, 0.3, 0],
            [0.2, 0.8, 0],
            [0, 0.9, 0.1],
            [0, 0.7, 0.3],
            [0, 0.1, 0.9],
        ]
    ),
    "skip": np.array(
        [
            [0.9, 0.1, 0],
            [0.8, 0.2, 0],
            [0.5, 0.2, 0.3],
            [0.1, 0.1, 0.8],
            [0, 0.1, 0.9],
            [0, 0, 1],
        ]
    ),
    "repeat": np.array(
        [
            [0.9, 0.1, 0],
            [0.2, 0.8, 0],
            [0.8, 0.2, 0],
            [0.1, 0.9, 0],
            [0, 0.8, 0.2],
            [0, 0.1, 0.9],
        ]
    ),
}


def expand(durations: list[int] | tuple[int, ...]) -> list[int]:
    """The sound of every frame: ``[2, 3, 1]`` gives ``[0, 0, 1, 1, 1, 2]``."""
    return [i for i, n in enumerate(durations) for _ in range(n)]


def alignment(durations: list[int] | tuple[int, ...]) -> np.ndarray:
    """The alignment matrix: one row per frame, one column per sound, one 1 in each row."""
    a = np.zeros((sum(durations), len(durations)))
    for row, col in enumerate(expand(durations)):
        a[row, col] = 1.0
    return a


def scale(durations: list[int] | tuple[int, ...], alpha: float) -> list[int]:
    """Every length times ``alpha``, rounded to whole frames with halves going up."""
    return [int(np.floor(n * alpha + 0.5 + 1e-9)) for n in durations]


def frame_ms(hop: int, fs: int) -> float:
    """The time one frame stands for, in milliseconds."""
    return 1000 * hop / fs


def focus(a: np.ndarray) -> list[int]:
    """The sound each frame attends to most (the first, when two tie)."""
    return [int(np.argmax(row)) for row in a]


def verdict(path: list[int]) -> dict:
    """Which sounds are never the focus, and whether the focus ever goes back."""
    skipped = [i for i in range(len(TOKENS)) if i not in path]
    back = any(b < a for a, b in zip(path, path[1:]))
    said = [v for i, v in enumerate(path) if i == 0 or v != path[i - 1]]
    return {
        "skipped": skipped,
        "back": back,
        "said": said,
        "ok": not back and not skipped,
    }
