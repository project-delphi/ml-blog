"""Part 5: score a whole forecast distribution, and see what is wrong with it.

1. A made-up daily series whose noise is three times as loud in two stretches. Its
   true forecast distribution is known. Forecasts that share the true centre and
   differ only in their spread are scored with CRPS, the log score, coverage and
   the PIT histogram, on all days and on the quiet and the loud days apart.
2. ETTh1, the oil temperature of a transformer per hour. A ridge forecasts the next
   hour; the spread comes from all past errors, from the last week's or from the
   last day's. Hours are split by how large the errors of the day before were.
"""

from __future__ import annotations

import numpy as np

from .. import artifacts, data, metrics, synth
from ..models import LagModel
from ..spread import expanding_rms, rolling_rms

SPEC = synth.Spec(
    n=3000,
    period=7,
    level=100.0,
    season=0.05,
    noise=0.02,
    ar=0.5,
    hetero=3.0,
    loud=((0.2, 0.4), (0.6, 0.8)),
)
FIRST = 600  # the first scored day: one quiet stretch is history
WINDOW = 30  # days of errors behind the rolling spread
BINS = 10
LEVEL = 0.8
PICTURE = (1725, 1875)  # days drawn by the widget: the change at day 1,800
# The widget scores the series from its file. With the usual five digits a day at
# the very edge of an interval can change sides; with eight, none does.
DIGITS = {"widgets/part05": 8}

LABELS = {
    "oracle": "True spread",
    "one": "One spread, from all past errors",
    "rolling": "Spread from the last 30 errors",
    "narrow": "True spread, halved",
    "wide": "True spread, doubled",
    "shifted": "True spread, centre one spread too high",
}


def score(y: np.ndarray, mean: np.ndarray, sd: np.ndarray) -> dict:
    """CRPS, log score, coverage and width at 80%, and the PIT histogram."""
    lower, upper = metrics.gaussian_interval(mean, sd, LEVEL)
    return {
        "n": len(y),
        "crps": metrics.crps_gaussian(y, mean, sd),
        "logs": metrics.log_score_gaussian(y, mean, sd),
        "coverage": metrics.coverage(y, lower, upper),
        "width": metrics.width(lower, upper),
        "pit": metrics.pit_histogram(metrics.pit_gaussian(y, mean, sd), BINS),
    }


def sliced(
    y: np.ndarray, mean: np.ndarray, sd: np.ndarray, slices: dict[str, np.ndarray]
) -> dict:
    """Score the forecasts on each slice of the days."""
    return {name: score(y[keep], mean[keep], sd[keep]) for name, keep in slices.items()}


def synthetic() -> tuple[dict, dict]:
    """The made-up series: the page's table and the widget's arrays."""
    series = synth.generate(SPEC, "part05")
    n = SPEC.n
    mean, sd = np.full(n, np.nan), np.full(n, np.nan)
    for origin in range(n - 1):
        ahead, spread = synth.oracle(series, origin, 1)
        mean[origin + 1], sd[origin + 1] = ahead[0], spread[0]
    error = series.y - mean
    error[0] = 0.0  # day 0 has no forecast; it is never scored
    # Everything below is scored on the numbers as the widget's file holds them,
    # so that the page and the widget count the same outcomes inside an interval.
    digits = DIGITS["widgets/part05"]
    y, mean, sd = (artifacts.stored(v, digits) for v in (series.y, mean, sd))
    spreads = {
        "oracle": sd,
        "one": artifacts.stored(expanding_rms(error, 50), digits),
        "rolling": artifacts.stored(rolling_rms(error, WINDOW, 50), digits),
        "narrow": 0.5 * sd,
        "wide": 2.0 * sd,
        "shifted": sd,
    }
    centres = {key: mean for key in spreads} | {"shifted": mean + sd}
    scored = np.arange(n) >= FIRST
    loud = series.sd > 1.5 * series.sd.min()
    slices = {"all": scored, "quiet": scored & ~loud, "loud": scored & loud}
    page = {
        "n": n,
        "scored": int(scored.sum()),
        "sd": {"quiet": float(series.sd.min()), "loud": float(series.sd.max())},
        "window": WINDOW,
        "labels": LABELS,
        "table": {
            key: sliced(y, centres[key], spreads[key], slices) for key in spreads
        },
    }
    keep = np.flatnonzero(scored)
    widget = {
        "first": FIRST,
        "picture": list(PICTURE),
        "y": y[keep],
        "mean": mean[keep],
        "loud": loud[keep].astype(int),
        "spread": {key: spreads[key][keep] for key in ("oracle", "one", "rolling")},
        "labels": {key: LABELS[key] for key in ("oracle", "one", "rolling")},
        "quiet_sd": float(series.sd.min()),
    }
    return page, widget


def transformer() -> tuple[data.Series, dict]:
    """ETTh1: next-hour forecasts with three spreads, on calm and on rough hours."""
    series = data.load("etth1")
    y = series.y
    initial, refit, warm = 24 * 60, 168, 24 * 14
    model = LagModel(24, 24)
    centre = np.full(len(y), np.nan)
    for origin in range(initial - 1, len(y) - 1):
        if (origin - (initial - 1)) % refit == 0:
            model.fit(y[: origin + 1], 1)
        centre[origin + 1] = model.predict(y[: origin + 1], 1)[0]
    made = np.arange(len(y)) >= initial
    actual, centre = y[made], centre[made]
    error = actual - centre
    spreads = {
        "one": expanding_rms(error, warm),
        "week": rolling_rms(error, 168, warm),
        "day": rolling_rms(error, 24, warm),
    }
    scored = np.arange(len(error)) >= warm
    # A split that was known at the origin: how large were the last 24 errors?
    recent = rolling_rms(error, 24, warm)
    rough = recent > np.median(recent[scored])
    slices = {"all": scored, "calm": scored & ~rough, "rough": scored & rough}
    z = error[scored] / spreads["week"][scored]
    half = len(error) // 2
    naive = np.abs(np.diff(y))[initial - 1 :][warm:]
    return series, {
        "n": len(y),
        "scored": int(scored.sum()),
        "unit": series.unit,
        "mae": float(np.mean(np.abs(error[scored]))),
        "naive_mae": float(np.mean(naive)),
        "rms": {
            "first": float(np.sqrt(np.mean(error[warm:half] ** 2))),
            "second": float(np.sqrt(np.mean(error[half:] ** 2))),
        },
        # 3 for a normal distribution. Above it, large errors come too often.
        "kurtosis": float(np.mean(z**4) / np.mean(z**2) ** 2),
        "labels": {
            "one": "One spread, from all past errors",
            "week": "Spread from the last week",
            "day": "Spread from the last day",
        },
        "table": {
            key: sliced(actual, centre, spread, slices)
            for key, spread in spreads.items()
        },
        # The smallest spread each forecast ever stated, and its worst miss,
        # counted in spreads.
        "extremes": {
            key: {
                "min_sd": float(spread[scored].min()),
                "max_z": float(np.max(np.abs(error[scored] / spread[scored]))),
            }
            for key, spread in spreads.items()
        },
    }


def example() -> dict:
    """The page's worked example: two outcomes under two normal forecasts."""
    out = {}
    for name, sd in (("honest", 1.0), ("sure", 0.5)):
        for outcome in (0.5, 4.0):
            y, mean, spread = np.array([outcome]), np.array([0.0]), np.array([sd])
            out[f"{name}_{outcome:g}"] = {
                "sd": sd,
                "outcome": outcome,
                "crps": metrics.crps_gaussian(y, mean, spread),
                "logs": metrics.log_score_gaussian(y, mean, spread),
                "pit": float(metrics.pit_gaussian(y, mean, spread)[0]),
            }
    return out


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    page, widget = synthetic()
    series, etth1 = transformer()
    meta = artifacts.describe(series)
    return {
        "part05": {
            "meta": meta,
            "bins": BINS,
            "level": LEVEL,
            "synthetic": page,
            "etth1": etth1,
            "example": example(),
        },
        "widgets/part05": {"meta": artifacts.describe(), **widget},
    }
