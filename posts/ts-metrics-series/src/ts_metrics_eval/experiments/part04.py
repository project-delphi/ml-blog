"""Part 4: score a quantile and an interval.

One-step forecasts of two daily series. Every forecast is a normal distribution: a
centre and a spread. Four ways of getting the two:

- ``ridge``: a ridge on the last seven days; the spread is the sd of its training
  residuals;
- ``trees_fit``: boosted trees on the same inputs; the spread is the sd of their
  training residuals, which a flexible model makes far too small;
- ``trees_past``: the same trees; the spread is the root mean square of their
  errors at earlier origins, which is all that was known at the origin;
- ``climate``: the mean and the sd of the training window, and no model at all.

All four are scored on the same origins with coverage, mean width, the interval
score and the pinball loss of the two ends.
"""

from __future__ import annotations

import numpy as np
from scipy import special

from .. import artifacts, data, metrics
from ..models import LagModel
from ..spread import expanding_rms

LEVELS = (0.5, 0.8, 0.95)
TAIL = 90  # days drawn by the widget
MULTIPLIERS = np.round(2.0 ** (np.arange(-8, 13) / 4), 2)  # 0.25 to 8, the slider

LABELS = {
    "ridge": "Ridge",
    "trees_fit": "Trees, spread from the fit",
    "trees_past": "Trees, spread from past errors",
    "climate": "Long-run average",
}

PLANS = {
    # initial: days before the first origin; warm: origins that only feed the
    # past-error spread and are not scored; refit: days between two fits.
    "births": {"label": "Births", "initial": 120, "warm": 45, "refit": 1},
    "melbourne": {
        "label": "Melbourne lows",
        "initial": 730,
        "warm": 120,
        "refit": 30,
        "harmonics": 2,
    },
}


def one_step(y: np.ndarray, initial: int, model: LagModel, refit: int) -> dict:
    """Forecast every next day. The spread is the sd of the training residuals."""
    mean, sd, actual = [], [], []
    spread = np.nan
    for origin in range(initial - 1, len(y) - 1):
        train = y[: origin + 1]
        if (origin - (initial - 1)) % refit == 0:
            model.fit(train, 1)
            X, label, _ = model.table(train, 1)
            spread = float(np.std(label - model.fitted[1].predict(X), ddof=1))
        mean.append(model.predict(train, 1)[0])
        sd.append(spread)
        actual.append(y[origin + 1])
    return {"actual": np.array(actual), "mean": np.array(mean), "sd": np.array(sd)}


def climate(y: np.ndarray, initial: int) -> dict:
    """The mean and the sd of everything before the origin."""
    origins = range(initial - 1, len(y) - 1)
    return {
        "mean": np.array([y[: o + 1].mean() for o in origins]),
        "sd": np.array([y[: o + 1].std(ddof=1) for o in origins]),
    }


def score(actual: np.ndarray, mean: np.ndarray, sd: np.ndarray, level: float) -> dict:
    """Coverage, width, interval score and the pinball loss of the two ends."""
    alpha = 1 - level
    lower, upper = metrics.gaussian_interval(mean, sd, level)
    return {
        "coverage": metrics.coverage(actual, lower, upper),
        "width": metrics.width(lower, upper),
        "score": metrics.interval_score(actual, lower, upper, alpha),
        "below": float(np.mean(actual < lower)),
        "above": float(np.mean(actual > upper)),
        "pinball_lower": metrics.pinball(actual, lower, alpha / 2),
        "pinball_upper": metrics.pinball(actual, upper, 1 - alpha / 2),
    }


def best_multiplier(
    actual: np.ndarray, mean: np.ndarray, sd: np.ndarray, level: float
) -> dict:
    """The multiple of the spread with the lowest interval score, on a fine grid."""
    grid = np.round(np.exp(np.linspace(np.log(0.2), np.log(12), 400)), 4)
    scores = [
        metrics.interval_score(
            actual, *metrics.gaussian_interval(mean, k * sd, level), 1 - level
        )
        for k in grid
    ]
    k = float(grid[int(np.argmin(scores))])
    lower, upper = metrics.gaussian_interval(mean, k * sd, level)
    return {
        "multiplier": k,
        "score": float(np.min(scores)),
        "coverage": metrics.coverage(actual, lower, upper),
    }


def forecasts(name: str) -> tuple[data.Series, dict, np.ndarray]:
    """The four forecasts of one series, and which origins are scored."""
    series, plan = data.load(name), PLANS[name]
    y = series.y
    lags, period = 7, series.period
    harmonics = plan.get("harmonics", 0)
    ridge = one_step(
        y, plan["initial"], LagModel(lags, period, harmonics), plan["refit"]
    )
    trees = one_step(
        y,
        plan["initial"],
        LagModel(lags, period, harmonics, kind="gbdt", name=f"part04-{name}"),
        plan["refit"],
    )
    actual = ridge["actual"]
    out = {
        "ridge": {"mean": ridge["mean"], "sd": ridge["sd"]},
        "trees_fit": {"mean": trees["mean"], "sd": trees["sd"]},
        "trees_past": {
            "mean": trees["mean"],
            "sd": expanding_rms(actual - trees["mean"], plan["warm"]),
        },
        "climate": climate(y, plan["initial"]),
    }
    keep = np.arange(len(actual)) >= plan["warm"]
    return series, {"actual": actual, "by": out}, keep


def example() -> dict:
    """The worked example of the page: one outcome, three 80% intervals."""
    y, alpha = np.array([50.0]), 0.2
    out = {}
    for name, (lower, upper) in {
        "narrow": (40.0, 48.0),
        "right": (38.0, 52.0),
        "wide": (0.0, 100.0),
    }.items():
        lo, hi = np.array([lower]), np.array([upper])
        out[name] = {
            "lower": lower,
            "upper": upper,
            "score": metrics.interval_score(y, lo, hi, alpha),
            "pinball_lower": metrics.pinball(y, lo, alpha / 2),
            "pinball_upper": metrics.pinball(y, hi, 1 - alpha / 2),
        }
    # The pinball loss of a 0.9 quantile forecast of 48 when 50 happens, and of 52.
    out["pinball"] = {
        "under": metrics.pinball(y, np.array([48.0]), 0.9),
        "over": metrics.pinball(y, np.array([52.0]), 0.9),
    }
    return out


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    page = {"levels": list(LEVELS), "labels": LABELS, "series": {}, "table": {}}
    widget = {"labels": LABELS, "multipliers": MULTIPLIERS, "series": {}}
    used = []
    for name, plan in PLANS.items():
        series, f, keep = forecasts(name)
        used.append(series)
        actual = f["actual"][keep]
        n = int(keep.sum())
        page["series"][name] = {
            "label": plan["label"],
            "unit": series.unit,
            "n": len(series),
            "origins": n,
            "initial": plan["initial"],
            "warm": plan["warm"],
            "mean": float(series.y.mean()),
            "sd": float(series.y.std(ddof=1)),
            "low": float(series.y.min()),
            "high": float(series.y.max()),
            # One standard error of a measured coverage, if the level is right.
            "se": {
                str(level): float(np.sqrt(level * (1 - level) / n)) for level in LEVELS
            },
        }
        page["table"][name] = {}
        widget["series"][name] = {
            "label": plan["label"],
            "unit": series.unit,
            "origins": n,
            "end": "1959-12-31" if name == "births" else "1990-12-31",
            "tail": {"actual": f["actual"][-TAIL:]},
            # A fixed range for the picture, so that it does not jump as the
            # interval is widened: the tail, and two typical spreads around it.
            "range": [
                float(
                    np.floor(f["actual"][-TAIL:].min() - 2 * f["by"]["ridge"]["sd"][-1])
                ),
                float(
                    np.ceil(f["actual"][-TAIL:].max() + 2 * f["by"]["ridge"]["sd"][-1])
                ),
            ],
            "by": {},
        }
        for key, one in f["by"].items():
            mean, sd = one["mean"][keep], one["sd"][keep]
            page["table"][name][key] = {
                "mae": metrics.mae(actual, mean),
                "sd": float(sd.mean()),
                **{str(level): score(actual, mean, sd, level) for level in LEVELS},
                "best": {
                    str(level): best_multiplier(actual, mean, sd, level)
                    for level in LEVELS
                },
            }
            # The widget needs, per forecast, how many spreads the outcome lay from
            # the centre (z) and the spread itself. Sorted by z: the order in time
            # is not needed and is not published.
            z = (actual - mean) / sd
            order = np.argsort(z)
            widget["series"][name]["by"][key] = {
                "z": z[order],
                "sd": sd[order],
                "tail": {"mean": one["mean"][-TAIL:], "sd": one["sd"][-TAIL:]},
            }
    meta = artifacts.describe(*used)
    page["example"] = example()
    page["z"] = {str(level): float(special.ndtri(0.5 + level / 2)) for level in LEVELS}
    return {
        "part04": {"meta": meta, **page},
        "widgets/part04": {"meta": meta, **widget},
    }
