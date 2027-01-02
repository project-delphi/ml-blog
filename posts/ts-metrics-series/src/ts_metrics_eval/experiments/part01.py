"""Part 1: rolling-origin splits, and what each leak is worth.

Data: AirPassengers. Every number is a mean absolute error in thousand passengers.

1. Three forecasters from 72 origins, with an expanding and a sliding window.
2. Shortcuts that let a model see the future, each next to its honest version on
   the same origins: random k-fold, rows split without a gap, and preprocessing
   fitted to the whole series.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

from .. import artifacts, backtest, baselines, data, splits
from ..models import LagModel
from ..seeds import rng, seed_for

INITIAL = 72  # months in the first training set
HORIZON = 12
WINDOW = 72  # months in a sliding window
STEPS = 18  # forecast steps kept for the widget: a gap of 6 and a horizon of 12
# The widget takes every fold's error from the forecast paths in its file. With the
# usual five digits its errors would differ from the page's in the fourth digit.
DIGITS = {"widgets/part01": 8}
DRAWS = 20  # random partitions, and random sets of missing months

MODELS = {
    "snaive": "Seasonal naive",
    "ridge": "Ridge on lags",
    "trees": "Trees on lags",
}


def forecasters(period: int) -> dict[str, backtest.Forecaster]:
    """The three methods of the part, as functions of (training values, steps)."""
    return {
        "snaive": lambda train, h: baselines.seasonal_naive(train, h, period),
        "ridge": lambda train, h: LagModel(12, period, kind="ridge").forecast(train, h),
        "trees": lambda train, h: LagModel(12, period, kind="gbdt").forecast(train, h),
    }


def _trees(name: str) -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(
        max_iter=200,
        learning_rate=0.08,
        max_leaf_nodes=15,
        min_samples_leaf=10,
        l2_regularization=1.0,
        random_state=seed_for("part01", name) % (2**31),
    )


# ------------------------------------------------------------------- k-fold


def kfold_lags(y: np.ndarray, period: int, kind: str) -> dict:
    """One step ahead with a model on lags: rolling origin against random 5-fold."""
    model = LagModel(12, period, kind=kind)
    X, label, when = model.table(y, 1)
    scored = when >= INITIAL
    honest = np.array(
        [LagModel(12, period, kind=kind).forecast(y[:t], 1)[0] for t in when[scored]]
    )
    reported = []
    for draw in range(DRAWS):
        forecast = np.empty(len(when))
        for part in splits.kfold_random(len(when), 5, "part01", kind, draw):
            rest = np.setdiff1d(np.arange(len(when)), part)
            forecast[part] = model._new(1).fit(X[rest], label[rest]).predict(X[part])
        reported.append(np.mean(np.abs(label - forecast)[scored]))
    return _row(np.mean(np.abs(label[scored] - honest)), reported)


def kfold_calendar(y: np.ndarray, period: int) -> dict:
    """Trees on the month number and the month of the year: no lags at all."""
    t = np.arange(len(y))
    X = np.column_stack([t, t % period])
    scored = t >= INITIAL
    honest = np.array(
        [_trees("calendar").fit(X[:i], y[:i]).predict(X[[i]])[0] for i in t[scored]]
    )
    reported = []
    for draw in range(DRAWS):
        forecast = np.empty(len(y))
        for part in splits.kfold_random(len(y), 5, "part01", "calendar", draw):
            rest = np.setdiff1d(t, part)
            forecast[part] = _trees("calendar").fit(X[rest], y[rest]).predict(X[part])
        reported.append(np.mean(np.abs(y - forecast)[scored]))
    return _row(np.mean(np.abs(y[scored] - honest)), reported)


# ---------------------------------------------------------------------- gap


def no_gap(y: np.ndarray, period: int) -> dict:
    """Twelve steps ahead, direct. The careless version splits rows by the month
    they were made in, so its last eleven training labels lie after the origin.
    """
    h = HORIZON
    model = LagModel(12, period, kind="ridge", strategy="direct")
    X, label, when = model.table(y, h)
    made = when - h
    honest, careless, actual = [], [], []
    for origin in range(INITIAL - 1, len(y) - h):
        row = np.flatnonzero(made == origin)
        known = when <= origin
        earlier = made < origin
        splits.assert_labels_known(when[known], origin)
        honest.append(model._new(h).fit(X[known], label[known]).predict(X[row])[0])
        careless.append(
            model._new(h).fit(X[earlier], label[earlier]).predict(X[row])[0]
        )
        actual.append(y[origin + h])
    actual = np.array(actual)
    return _row(np.mean(np.abs(actual - honest)), [np.mean(np.abs(actual - careless))])


# ------------------------------------------------------------ preprocessing

Whole = Callable[[np.ndarray, int, bool], np.ndarray]


def seasonal_index(y: np.ndarray, period: int = 12) -> np.ndarray:
    """Classical multiplicative seasonal indices, from a centred moving average."""
    half = period // 2
    kernel = np.r_[0.5, np.ones(period - 1), 0.5] / period
    trend = np.convolve(y, kernel, mode="valid")
    ratio = y[half : len(y) - half] / trend
    position = np.arange(half, len(y) - half) % period
    index = np.array([ratio[position == j].mean() for j in range(period)])
    return index / index.mean()


def with_scaler(y: np.ndarray, origin: int, whole: bool) -> np.ndarray:
    """Standardise, forecast with the ridge, undo the standardising."""
    seen = y if whole else y[: origin + 1]
    centre, spread = seen.mean(), seen.std()
    scaled = (y[: origin + 1] - centre) / spread
    return LagModel(12, 12, kind="ridge").forecast(scaled, HORIZON) * spread + centre


def with_seasonal_index(y: np.ndarray, origin: int, whole: bool) -> np.ndarray:
    """Divide by seasonal indices, forecast with a ridge on 6 lags, multiply back."""
    index = seasonal_index(y if whole else y[: origin + 1])
    adjusted = y[: origin + 1] / index[np.arange(origin + 1) % 12]
    ahead = origin + 1 + np.arange(HORIZON)
    return LagModel(6, kind="ridge").forecast(adjusted, HORIZON) * index[ahead % 12]


def with_trend_filter(y: np.ndarray, origin: int, whole: bool) -> np.ndarray:
    """Carry a smoothed trend forward at its last slope, times the seasonal index.

    The smoother is a centred 12-month average: its value for a month uses the six
    months after it. Inside the fold it therefore ends six months before the origin
    and has to be carried forward from there.
    """
    kernel = np.r_[0.5, np.ones(11), 0.5] / 12
    if whole:
        trend = np.convolve(y, kernel, mode="valid")  # position i is month i + 6
        level, slope = trend[origin - 6], trend[origin - 6] - trend[origin - 7]
    else:
        trend = np.convolve(y[: origin + 1], kernel, mode="valid")
        slope = trend[-1] - trend[-2]
        level = trend[-1] + 6 * slope
    index = seasonal_index(y[: origin + 1])
    ahead = origin + 1 + np.arange(HORIZON)
    return (level + slope * np.arange(1, HORIZON + 1)) * index[ahead % 12]


def preprocessing(y: np.ndarray, forecast: Whole, name: str) -> dict:
    """Score a forecaster with its preprocessing fitted to everything, then in-fold."""
    origins = [
        f.origin for f in splits.rolling_origin(len(y), HORIZON, initial=INITIAL)
    ]
    actual = np.array([y[o + 1 : o + 1 + HORIZON] for o in origins])
    score = {}
    for whole in (False, True):
        made = np.array([forecast(y, o, whole) for o in origins])
        score[whole] = float(np.mean(np.abs(actual - made)))
    # The honest version must pass the check. Whether the other one fails it says
    # whether the leak changes any forecast at all.
    splits.assert_future_blind(
        lambda s, o: forecast(s, o, False), y, 100, HORIZON, name, atol=1e-6
    )
    try:
        splits.assert_future_blind(
            lambda s, o: forecast(s, o, True), y, 100, HORIZON, name, atol=1e-6
        )
        caught = False
    except splits.LeakageError:
        caught = True
    return {**_row(score[False], [score[True]]), "caught": caught}


def interpolation(y: np.ndarray, period: int) -> dict:
    """Remove a fifth of the months, fill them in, forecast one step with the ridge.

    Filling by interpolation over the whole series uses the month after a hole.
    The honest version interpolates inside the training values only, so a hole at
    the origin takes the last value seen.
    """
    n, t = len(y), np.arange(len(y))
    origins = np.arange(INITIAL - 1, n - 1)
    honest, reported = [], []
    for draw in range(DRAWS):
        missing = rng("part01", "missing", draw).random(n) < 0.2
        missing[: period + 1] = False
        everything = np.interp(t, t[~missing], y[~missing])
        errors = {True: [], False: []}
        for o in origins:
            seen = ~missing[: o + 1]
            inside = np.interp(t[: o + 1], t[: o + 1][seen], y[: o + 1][seen])
            for whole, filled in ((True, everything[: o + 1]), (False, inside)):
                made = LagModel(12, period, kind="ridge").forecast(filled, 1)[0]
                errors[whole].append(abs(y[o + 1] - made))
        honest.append(np.mean(errors[False]))
        reported.append(np.mean(errors[True]))
    return _row(np.mean(honest), reported)


def _row(honest: float, reported: list[float]) -> dict:
    return {
        "honest": float(honest),
        "reported": float(np.mean(reported)),
        "low": float(np.min(reported)),
        "high": float(np.max(reported)),
        "draws": len(reported),
    }


# --------------------------------------------------------------------- build


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    series = data.load("airpassengers")
    y, period, n = series.y, series.period, len(series)
    methods = forecasters(period)

    # The honest forecasters cannot see past the origin: test it, not assume it.
    for name, forecast in methods.items():
        splits.assert_future_blind(
            lambda s, o, f=forecast: f(s[: o + 1], HORIZON), y, 100, HORIZON, name
        )

    scores, fold_mae, paths = {}, {}, {}
    for window, length in (("expanding", None), ("sliding", WINDOW)):
        # Scores: origins with a whole year ahead of them.
        folds = splits.rolling_origin(n, HORIZON, initial=INITIAL, window=length)
        result = backtest.run(y, methods, folds, period)
        scores[window], fold_mae[window] = {}, {}
        for name in methods:
            by_fold = result.by_origin(name)
            by_step = result.by_horizon(name)
            fold_mae[window][name] = by_fold
            scores[window][name] = {
                "mae": result.mae(name),
                "fold_low": by_fold.min(),
                "fold_high": by_fold.max(),
                "step_1": by_step[0],
                "step_12": by_step[-1],
            }
        # The widget: every origin that has at least one month ahead of it.
        paths[window] = {name: [] for name in methods}
        for origin in range(INITIAL - 1, n - 1):
            lo = 0 if length is None else origin - length + 1
            for name, forecast in methods.items():
                path = np.full(STEPS, np.nan)
                ahead = min(STEPS, n - 1 - origin)
                path[:ahead] = forecast(y[lo : origin + 1], ahead)
                paths[window][name].append(path)

    leaks = {
        "kfold_ridge": kfold_lags(y, period, "ridge"),
        "kfold_trees": kfold_lags(y, period, "gbdt"),
        "kfold_calendar": kfold_calendar(y, period),
        "no_gap": no_gap(y, period),
        "scaler": preprocessing(y, with_scaler, "scaler"),
        "seasonal": preprocessing(y, with_seasonal_index, "seasonal"),
        "trend": preprocessing(y, with_trend_filter, "trend"),
        "interpolation": interpolation(y, period),
    }

    meta = artifacts.describe(series)
    page = {
        "meta": meta,
        "series": {
            "n": n,
            "start": series.start,
            "unit": series.unit,
            "first": y[0],
            "last": y[-1],
            "low": y.min(),
            "high": y.max(),
        },
        "setup": {
            "initial": INITIAL,
            "horizon": HORIZON,
            "window": WINDOW,
            "folds": n - INITIAL - HORIZON + 1,
            "draws": DRAWS,
        },
        "models": MODELS,
        "scores": scores,
        "fold_mae": fold_mae,
        "leaks": leaks,
    }
    widget = {
        "meta": meta,
        "y": y,
        "start": [1949, 1],
        "period": period,
        "first_origin": INITIAL - 1,
        "steps": STEPS,
        "models": MODELS,
        "windows": {"expanding": "Expanding", "sliding": "Sliding, 6 years"},
        "paths": paths,
    }
    return {"part01": page, "widgets/part01": widget}
