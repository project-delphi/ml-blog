"""Part 4: choosing recorded pieces. A toy unit-selection search on two real words.

The clip says "master" twice. Each is cut into three pieces (the cut points were
estimated by eye from where the power moves above 4 kHz for the "s"). The *sound* is
measured. The *costs* are made up, small enough to add by hand.
"""

from __future__ import annotations

from itertools import product

import numpy as np

from hmspeak import paths
from hmspeak.audio import pcm_to_float, read_wav, rms
from hmspeak.prosody import pitch_track

UNITS: tuple[str, ...] = ("ma", "s", "ter")
#: Start and end of each piece, in seconds. A is the first "Master", B the second.
CUTS: dict[str, tuple[tuple[float, float], ...]] = {
    "A": ((0.020, 0.250), (0.250, 0.345), (0.345, 0.475)),
    "B": ((2.195, 2.450), (2.450, 2.545), (2.545, 2.700)),
}
#: Made-up target costs: how badly each piece fits what the sentence wants there.
TARGET: dict[str, tuple[int, ...]] = {"A": (1, 2, 4), "B": (3, 1, 1)}
#: Made-up join costs for changing recording at the boundary after piece 0 and piece 1.
JOIN: tuple[int, ...] = (4, 1)


def join_cost(boundary: int, left: str, right: str) -> int:
    """Zero when both pieces come from the same recording, as they were neighbours there."""
    return 0 if left == right else JOIN[boundary]


def all_paths() -> list[str]:
    """The eight ways to pick one recording per piece, as strings such as ``"AAB"``."""
    return ["".join(p) for p in product("AB", repeat=len(UNITS))]


def cost(path: str, w: float) -> dict[str, float]:
    """Target cost, join cost and their weighted total for one path."""
    target = sum(TARGET[k][i] for i, k in enumerate(path))
    join = sum(join_cost(i, path[i], path[i + 1]) for i in range(len(path) - 1))
    return {"target": target, "join": join, "total": target + w * join}


def ranked(w: float) -> list[tuple[str, float]]:
    """Every path with its total, cheapest first; ties in alphabetical order."""
    return sorted(
        ((p, cost(p, w)["total"]) for p in all_paths()), key=lambda t: (t[1], t[0])
    )


def viterbi(w: float) -> dict:
    """The cheapest path by dynamic programming, with the table it fills on the way.

    ``best[i][k]`` is the cheapest total of any path that ends at piece ``i`` in
    recording ``k``. ``back[i][k]`` is the recording it came from.
    """
    names = "AB"
    best = [[float(TARGET[k][0]) for k in names]]
    back: list[list[str | None]] = [[None, None]]
    for i in range(1, len(UNITS)):
        row, came = [], []
        for k in names:
            options = [
                best[i - 1][j] + w * join_cost(i - 1, names[j], k) for j in range(2)
            ]
            j = int(np.argmin(options))
            row.append(options[j] + TARGET[k][i])
            came.append(names[j])
        best.append(row)
        back.append(came)
    k = int(np.argmin(best[-1]))
    path = [names[k]]
    for i in range(len(UNITS) - 1, 0, -1):
        path.append(back[i][names.index(path[-1])])
    return {
        "best": best,
        "back": back,
        "path": "".join(reversed(path)),
        "total": best[-1][k],
    }


def greedy(w: float) -> str:
    """Pick each piece in turn by its own cost and the join to the piece before it."""
    path = min("AB", key=lambda k: TARGET[k][0])
    for i in range(1, len(UNITS)):
        path += min(
            "AB", key=lambda k: TARGET[k][i] + w * join_cost(i - 1, path[-1], k)
        )
    return path


def at(seconds: float, fs: int) -> int:
    """A time as a sample index, halves rounded up (as JavaScript's ``Math.round`` does)."""
    return int(np.floor(seconds * fs + 0.5))


def piece(y: np.ndarray, fs: int, recording: str, i: int) -> np.ndarray:
    """The samples of piece ``i`` of one recording."""
    start, end = CUTS[recording][i]
    return y[at(start, fs) : at(end, fs)]


def concatenate(y: np.ndarray, fs: int, path: str, fade_ms: float = 0.0) -> np.ndarray:
    """Glue the three pieces of a path. A cross-fade is applied only where recordings change."""
    out = piece(y, fs, path[0], 0).copy()
    n = round(fade_ms / 1000 * fs)
    for i in range(1, len(path)):
        nxt = piece(y, fs, path[i], i)
        if path[i] != path[i - 1] and n > 0:
            ramp = np.arange(1, n + 1) / (n + 1)
            out[-n:] = out[-n:] * (1 - ramp) + nxt[:n] * ramp
            nxt = nxt[n:]
        out = np.concatenate([out, nxt])
    return out


def measured() -> dict:
    """Length, level and median pitch of each of the six pieces, measured on the clip."""
    wav = read_wav(paths.CLIP)
    y = pcm_to_float(wav.pcm)
    track = pitch_track(y, wav.fs)
    out: dict[str, list[dict]] = {}
    for k, cuts in CUTS.items():
        out[k] = []
        for i, (start, end) in enumerate(cuts):
            voiced = track.between(start, end)
            out[k].append(
                {
                    "unit": UNITS[i],
                    "ms": round(1000 * (end - start)),
                    "samples": at(end, wav.fs) - at(start, wav.fs),
                    "db": round(20 * np.log10(rms(piece(y, wav.fs, k, i))), 1),
                    "pitch": None
                    if UNITS[i] == "s" or len(voiced) < 3
                    else round(float(np.median(voiced))),
                }
            )
    return out


def hmm_expected_frames(stay: float) -> float:
    """Mean number of frames spent in a state that repeats with probability ``stay``."""
    return 1.0 / (1.0 - stay)
