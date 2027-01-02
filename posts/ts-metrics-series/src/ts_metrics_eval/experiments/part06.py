"""Part 6: the error at every step ahead, and two ways of forecasting many steps.

Hourly air temperature in Jena, 2020. From about a thousand origins, seven hours
apart so that they fall on every hour of the day, eight methods forecast the next
48 hours:

- ``naive``, ``snaive``: the last value; the same hour yesterday;
- ``ridge_rec``, ``trees_rec``: one model for the next hour, fed its own forecasts;
- ``ridge_dir``, ``trees_dir``: one model per step, 48 of them;
- ``sarima``, ``ets``: weights refitted every four weeks on the last 60 days, and
  the state brought up to the origin over the last 30 days.

The forecasts are the slow half and are cached; the scores are computed from them.
"""

from __future__ import annotations

import numpy as np

from .. import artifacts, baselines, cache, data, models, seeds
from ..models import LagModel

HORIZON = 48
INITIAL = 24 * 60  # hours before the first origin
STEP = 7  # hours between origins; no factor in common with 24
REFIT = 96  # origins between two fits: 96 * 7 hours = four weeks
FIT_WINDOW, STATE_WINDOW = 24 * 60, 24 * 30  # SARIMA and ETS
ORDER, SEASONAL = (2, 0, 1), (0, 1, 1, 24)
LAGS, PERIOD, HARMONICS = 24, 24, 2
SHOWN = (1, 6, 12, 24, 48)  # horizons of the page's table
BLOCKS = {
    "night": (0, 6),
    "morning": (6, 12),
    "afternoon": (12, 18),
    "evening": (18, 24),
}
BLOCK_LABELS = {
    "night": "Night, 0 to 6",
    "morning": "Morning, 6 to 12",
    "afternoon": "Afternoon, 12 to 18",
    "evening": "Evening, 18 to 24",
}

LABELS = {
    "naive": "Naive",
    "snaive": "Seasonal naive",
    "ridge_rec": "Ridge, recursive",
    "ridge_dir": "Ridge, direct",
    "trees_rec": "Trees, recursive",
    "trees_dir": "Trees, direct",
    "sarima": "SARIMA",
    "ets": "ETS",
}


def lag_models() -> dict[str, LagModel]:
    """The four regressions on lagged values."""
    common = {"lags": LAGS, "period": PERIOD, "harmonics": HARMONICS}
    # The trees learn the change from the last value: a tree cannot forecast a
    # temperature above any it was trained on, and summer follows winter.
    trees = {**common, "kind": "gbdt", "difference": True}
    return {
        "ridge_rec": LagModel(**common),
        "ridge_dir": LagModel(**common, strategy="direct"),
        "trees_rec": LagModel(**trees, name="part06-rec"),
        "trees_dir": LagModel(**trees, strategy="direct", name="part06-dir"),
    }


def forecasts() -> dict[str, np.ndarray]:
    """Every method's forecasts from every origin: arrays of origins by horizon."""
    y = data.load("jena").y
    origins = np.arange(INITIAL - 1, len(y) - HORIZON, STEP)  # last observed index
    out = {
        "origins": origins,
        "actual": np.stack([y[o + 1 : o + 1 + HORIZON] for o in origins]),
        "naive": np.stack([baselines.naive(y[: o + 1], HORIZON) for o in origins]),
        "snaive": np.stack(
            [baselines.seasonal_naive(y[: o + 1], HORIZON, PERIOD) for o in origins]
        ),
    }
    for key, model in lag_models().items():
        f = np.empty((len(origins), HORIZON))
        for i, o in enumerate(origins):
            train = y[: o + 1]
            if i % REFIT == 0:
                model.fit(train, HORIZON)
            f[i] = model.predict(train, HORIZON)
        out[key] = f
    sarima, ets = np.empty_like(out["naive"]), np.empty_like(out["naive"])
    for i, o in enumerate(origins):
        train = y[: o + 1]
        if i % REFIT == 0:
            weights = {
                "sarima": models.arima_params(train[-FIT_WINDOW:], ORDER, SEASONAL),
                "ets": models.ets_params(train[-FIT_WINDOW:], PERIOD),
            }
        recent = train[-STATE_WINDOW:]
        sarima[i] = models.arima_apply(
            recent, weights["sarima"], HORIZON, ORDER, SEASONAL
        )
        ets[i] = models.ets_apply(recent, weights["ets"], HORIZON, PERIOD)
    out["sarima"], out["ets"] = sarima, ets
    return out


def curves(f: dict[str, np.ndarray], rows: np.ndarray | None = None) -> dict:
    """Mean absolute and root mean squared error of each method at each horizon."""
    rows = slice(None) if rows is None else rows
    actual = f["actual"][rows]
    out = {}
    for key in LABELS:
        error = f[key][rows] - actual
        out[key] = {
            "mae": np.mean(np.abs(error), axis=0),
            "rmse": np.sqrt(np.mean(error**2, axis=0)),
            "bias": np.mean(error, axis=0),
        }
    return out


def slim(by: dict) -> dict:
    """Keep the two error curves of each method, for the widget."""
    return {k: {"mae": v["mae"], "rmse": v["rmse"]} for k, v in by.items()}


def behind(curve: np.ndarray, reference: np.ndarray) -> dict:
    """The steps at which a method is no better than the reference, as stretches."""
    runs: list[list[int]] = []
    for h in (int(i) + 1 for i in np.flatnonzero(curve >= reference)):
        if runs and runs[-1][1] == h - 1:
            runs[-1][1] = h
        else:
            runs.append([h, h])
    return {"runs": runs, "count": sum(last - first + 1 for first, last in runs)}


def against_recursive(by: dict, kind: str) -> dict:
    """Where the direct version of a model is better than the recursive one."""
    recursive, direct = by[f"{kind}_rec"]["mae"], by[f"{kind}_dir"]["mae"]
    worse = np.flatnonzero(direct >= recursive)
    # The step from which direct is better at every later step, if there is one.
    start = int(worse.max()) + 2 if worse.size else 1
    gap = np.abs(direct - recursive)
    return {
        "from": start if start <= HORIZON else None,
        "better": int(np.sum(direct < recursive)),
        "gap": float(gap.max()),
        "gap_step": int(gap.argmax()) + 1,
    }


def pull(f: dict[str, np.ndarray], y: np.ndarray, week: int = 168) -> dict:
    """The mean error at the last step, by whether the air is warmer than the history.

    A regression on lagged values forecasts a return toward the average of the
    history it was fitted on. This splits the origins by whether the last week was
    warmer or colder than that history, and gives each method's mean error there.
    """
    origins = f["origins"]
    history = np.array([y[: o + 1].mean() for o in origins])
    recent = np.array([y[o + 1 - week : o + 1].mean() for o in origins])
    error = {key: f[key][:, -1] - f["actual"][:, -1] for key in LABELS}
    out = {}
    for name, rows in (("warmer", recent > history), ("colder", recent <= history)):
        out[name] = {
            "n": int(rows.sum()),
            "history": float(history[rows].mean()),
            "recent": float(recent[rows].mean()),
            "bias": {key: float(error[key][rows].mean()) for key in LABELS},
        }
    return out


def summary(by: dict) -> dict:
    """The page's table: each method at a few steps.

    An average over steps is not stored here. The page and the widget both take it
    from the stored curves, so that a number rounded for the file and then rounded
    again for the reader cannot differ between them.
    """
    reference = by["snaive"]["mae"]
    out = {}
    for key, c in by.items():
        mae = c["mae"]
        out[key] = {
            "at": {str(h): float(mae[h - 1]) for h in SHOWN},
            "bias": {str(h): float(c["bias"][h - 1]) for h in SHOWN},
            # Against the same hour yesterday. The reference is behind nowhere.
            "behind": behind(mae, reference + (1e-12 if key == "snaive" else 0.0)),
        }
    return out


def winners(by: dict) -> dict:
    """Who has the lowest error at each step, as runs of steps, and on average."""
    runs = []
    for h in range(1, HORIZON + 1):
        # The two baselines state the same value at step 24: name the seasonal one.
        key = min(by, key=lambda k: (by[k]["mae"][h - 1], k != "snaive"))
        if runs and runs[-1]["method"] == key:
            runs[-1]["last"] = h
        else:
            runs.append({"method": key, "first": h, "last": h})
    mean = {key: float(np.mean(by[key]["mae"])) for key in by}
    return {"runs": runs, "mean": min(mean, key=mean.get)}


def origin_rows(f: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """The origins of each quarter of the day, by the clock hour of the first step."""
    hour = (f["origins"] + 1) % 24
    return {
        name: np.flatnonzero((hour >= low) & (hour < high))
        for name, (low, high) in BLOCKS.items()
    }


def by_target_hour(f: dict[str, np.ndarray], key: str) -> np.ndarray:
    """One method's mean absolute error by the clock hour that was forecast."""
    origin = f["origins"][:, None] + 1 + np.arange(HORIZON)[None, :]
    hour = origin % 24
    error = np.abs(f[key] - f["actual"])
    return np.array([np.nanmean(error[hour == h]) for h in range(24)])


def stored() -> dict[str, np.ndarray]:
    """The forecasts, from the cache when nothing they depend on has changed."""
    series = data.load("jena")
    key = cache.signature(
        HORIZON, INITIAL, STEP, REFIT, FIT_WINDOW, STATE_WINDOW, ORDER, SEASONAL,
        LAGS, PERIOD, HARMONICS, forecasts, lag_models, LagModel,
        models.season_position, models.arima_params, models.arima_apply,
        models._ets_model, models.ets_params, models.ets_apply, baselines.naive,
        baselines.seasonal_naive, seeds.seed_for, seeds.BASE, cache.digest(series.y),
    )  # fmt: skip
    return cache.cached("part06", key, forecasts)


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    series = data.load("jena")
    f = stored()
    by = curves(f)
    meta = artifacts.describe(series)
    setup = {
        "horizon": HORIZON,
        "initial": INITIAL,
        "step": STEP,
        "refit_hours": REFIT * STEP,
        "origins": len(f["origins"]),
        "lags": LAGS,
        "n": len(series),
        "low": float(series.y.min()),
        "high": float(series.y.max()),
        "missing": 0 if series.missing is None else len(series.missing),
        # Fits of each kind of model at one refit.
        "fits": {"recursive": 1, "direct": HORIZON},
    }
    page = {
        "meta": meta,
        "setup": setup,
        "labels": LABELS,
        "summary": summary(by),
        "winners": winners(by),
        "direct": {kind: against_recursive(by, kind) for kind in ("ridge", "trees")},
        "pull": pull(f, series.y),
        "curves": {k: {"mae": v["mae"], "bias": v["bias"]} for k, v in by.items()},
        "origin_hour": {
            name: {
                "n": len(rows),
                "mae": {k: v["mae"] for k, v in curves(f, rows).items()},
            }
            for name, rows in origin_rows(f).items()
        },
        "target_hour": {k: by_target_hour(f, k) for k in ("snaive", "ridge_rec")},
    }
    widget = {
        "meta": meta,
        "labels": LABELS,
        "origins": len(f["origins"]),
        "horizon": HORIZON,
        "blocks": {
            "all": {"label": "All day", "n": len(f["origins"]), "curves": slim(by)},
            **{
                name: {
                    "label": BLOCK_LABELS[name],
                    "n": len(rows),
                    "curves": slim(curves(f, rows)),
                }
                for name, rows in origin_rows(f).items()
            },
        },
    }
    return {"part06": page, "widgets/part06": widget}
