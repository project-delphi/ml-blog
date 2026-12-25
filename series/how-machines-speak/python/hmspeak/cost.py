"""Part 10: what a month of synthetic speech costs, three ways.

The same arithmetic as ``widgets/costkit.js``, written separately so that each checks the
other. The letters are the page's: ``H`` audio hours a month, ``h`` audio hours per
million characters, ``P`` dollars per million characters, ``g`` dollars per
instance-hour, ``T`` hours in the month, ``u`` the planned busy share, and ``v`` audio
hours made per billed compute hour while busy (streams / RTF).
"""

from __future__ import annotations

import csv
import gzip
import io
import math
from dataclasses import dataclass

import numpy as np

from hmspeak import paths

INSTANCE_PRICE = (
    0.8048  # g6.xlarge, US East (N. Virginia), Linux, on demand, read 2026-12-24
)
POLLY_EXAMPLE_HOURS = 83280 / 3600  # "~23 hours, 8 min" for 1 million characters
KOKORO_RULE_HOURS = 1000 / 60  # "1000 characters of input is about 1 minute of output"


@dataclass(frozen=True)
class Inputs:
    """Everything the calculator lets a reader type."""

    amount: float = 10_000_000
    unit: str = "characters"
    cpw: float = 6
    wpm: float = 150
    own_rate: float | None = None  # audio hours per million characters, if measured
    P: float = 16
    g: float = INSTANCE_PRICE
    fixed: float = 0
    rtf: float = 0.313
    streams: int = 1
    T: float = 730
    busy: float = 70
    starts: float = 30
    start_minutes: float = 5
    peak: int = 1
    warm: bool = False


def hours_per_million(cpw: float, wpm: float) -> float:
    """Audio hours in a million characters, at ``cpw`` characters a word and ``wpm`` words a minute."""
    return 1e6 / (cpw * wpm * 60)


def instances_for(H: float, capacity: float, warm: bool) -> int:
    """Always-on servers for ``H`` audio hours a month; one stays on if ``warm``."""
    need = math.ceil(H / capacity - 1e-9) if H > 0 else 0
    return max(need, 1 if warm else 0)


def plan(i: Inputs) -> dict:
    """The three monthly bills and the quantities behind them."""
    h = i.own_rate if i.own_rate is not None else hours_per_million(i.cpw, i.wpm)
    chars = i.amount * i.cpw if i.unit == "words" else i.amount
    H = chars / 1e6 * h
    v = i.streams / i.rtf
    capacity = v * i.T * i.busy / 100
    api = H * i.P / h
    work = i.g * H / v
    startup = i.g * i.starts * i.start_minutes / 60 if H > 0 else 0.0
    n = instances_for(H, capacity, i.warm)
    always = i.g * i.T * n + i.fixed
    cross = (i.g * i.T + i.fixed) * h / i.P if i.P > 0 else math.inf
    return {
        "h": h,
        "chars": chars,
        "H": H,
        "v": v,
        "capacity": capacity,
        "api": api,
        "batch": {"work": work, "startup": startup, "total": work + startup + i.fixed},
        "always": {"instances": n, "total": always},
        "crossing": {"H": cross, "fits": cross <= capacity + 1e-9},
        "forPeak": math.ceil(i.peak / i.streams - 1e-9),
        "cheapest": min(
            [("api", api), ("batch", work + startup + i.fixed), ("always", always)],
            key=lambda b: b[1],
        )[0],
    }


def steps(i: Inputs, count: int = 4) -> list[dict]:
    """The always-on staircase: what each step covers, costs, and where it beats the service."""
    p = plan(i)
    per_hour = i.P / p["h"]
    out = []
    for n in range(1, count + 1):
        lo, hi = (n - 1) * p["capacity"], n * p["capacity"]
        bill = i.g * i.T * n + i.fixed
        level = bill / per_hour if per_hour > 0 else math.inf
        out.append(
            {
                "instances": n,
                "from": lo,
                "to": hi,
                "bill": bill,
                "cheaperFrom": lo if level <= lo else level if level <= hi else None,
            }
        )
    return out


# ------------------------------------------------------------------- measured rates
def corpus_rates() -> dict[str, float]:
    """Characters, words and hours of LJ Speech, and the rates between them.

    Characters are those of the text as it is spoken (numbers written out), spaces and
    punctuation included: what a service that bills by the character would count.
    """
    with gzip.open(paths.CACHE / "ljspeech-stats.csv.gz") as f:
        rows = list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")))
    chars = np.array([int(r["spoken_chars"]) for r in rows], dtype=float)
    words = np.array([int(r["spoken_words"]) for r in rows], dtype=float)
    hours = np.array([int(r["samples"]) for r in rows], dtype=float) / 22050 / 3600
    each = hours / chars * 1e6  # one value per clip
    return {
        "clips": len(rows),
        "hours": float(hours.sum()),
        "chars_per_word": float(chars.sum() / words.sum()),
        "words_per_minute": float(words.sum() / (hours.sum() * 60)),
        "hours_per_million": float(hours.sum() / chars.sum() * 1e6),
        "clip_p05": float(np.percentile(each, 5)),
        "clip_p50": float(np.percentile(each, 50)),
        "clip_p95": float(np.percentile(each, 95)),
    }


def clip_rate(characters: int = 45, seconds: float = 69533 / 22050) -> float:
    """Audio hours per million characters for the series' one clip."""
    return seconds / 3600 / characters * 1e6
