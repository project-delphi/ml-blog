"""Part 2: four baselines and scaled errors, on the eight small series.

Every series gets a rolling origin with an expanding window. Five methods forecast
from the same origins: naive, seasonal naive, drift, a rolling mean, and a ridge
regression on lags. Errors are kept per step ahead, so the widget can score any
horizon up to the one used here.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .. import artifacts, backtest, baselines, data, splits
from ..models import LagModel

METHODS = {
    "naive": "Naive",
    "snaive": "Seasonal naive",
    "drift": "Drift",
    "mean": "Rolling mean",
    "ridge": "Ridge on lags",
}
BASELINES = ["naive", "snaive", "drift", "mean"]


@dataclass(frozen=True)
class Plan:
    """How one series is tested.

    Attributes:
        label: Name on the page.
        horizon: Steps ahead, H.
        initial: Training values in the first fold.
        step: Steps between origins.
        window: Values in the rolling mean.
        lags: Recent values the ridge sees.
        tail: Values before the last origin that the widget draws.
    """

    label: str
    horizon: int
    initial: int
    step: int
    window: int
    lags: int
    tail: int


PLANS = {
    "airpassengers": Plan("Airline passengers", 12, 72, 1, 12, 12, 60),
    "wineind": Plan("Wine sales", 12, 96, 1, 12, 12, 60),
    "woolyrnq": Plan("Woollen yarn", 8, 60, 1, 4, 4, 40),
    "births": Plan("Births", 7, 182, 3, 7, 7, 56),
    "melbourne": Plan("Melbourne lows", 14, 1825, 30, 365, 7, 90),
    "lynx": Plan("Lynx", 10, 60, 1, 10, 4, 50),
    "sunspots": Plan("Sunspots", 12, 1800, 12, 12, 12, 120),
    "shampoo": Plan("Shampoo", 6, 24, 1, 12, 12, 24),
}


def forecasters(period: int, plan: Plan) -> dict[str, backtest.Forecaster]:
    """The five methods for one series."""
    return {
        "naive": lambda train, h: baselines.naive(train, h),
        "snaive": lambda train, h: baselines.seasonal_naive(train, h, period),
        "drift": lambda train, h: baselines.drift(train, h),
        "mean": lambda train, h: baselines.rolling_mean(train, h, plan.window),
        "ridge": lambda train, h: LagModel(plan.lags, period).forecast(train, h),
    }


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    loaded = [data.load(name) for name in PLANS]
    page, widget = {}, {}
    for series in loaded:
        plan = PLANS[series.name]
        y, m, n = series.y, series.period, len(series)
        methods = forecasters(m, plan)
        folds = list(
            splits.rolling_origin(n, plan.horizon, initial=plan.initial, step=plan.step)
        )
        result = backtest.run(y, methods, folds, m)

        mae = {k: result.mae(k) for k in methods}
        best = min(BASELINES, key=lambda k: mae[k])
        fold_ratio = result.by_origin("ridge") / result.by_origin(best)
        page[series.name] = {
            "label": plan.label,
            "n": n,
            "period": m,
            "step": series.step,
            "start": series.start,
            "unit": series.unit,
            "horizon": plan.horizon,
            "folds": len(folds),
            "window": plan.window,
            "lags": plan.lags,
            "scale": float(result.scale.mean()),
            "mae": mae,
            "mase": {k: result.mase(k) for k in methods},
            "rmsse": {k: result.rmsse(k) for k in methods},
            "best": best,
            "relative": mae["ridge"] / mae[best],
            # In how many folds the ridge beat the best baseline.
            "wins": float(np.mean(fold_ratio < 1)),
        }

        # The widget: errors by step, and one forecast to look at.
        last = folds[-1].origin
        start = max(0, last + 1 - plan.tail)
        scaled = {k: np.abs(result.error(k)) / result.scale[:, None] for k in methods}
        squared = {
            k: result.error(k) ** 2 / result.scale2[:, None] ** 2 for k in methods
        }
        widget[series.name] = {
            "label": plan.label,
            "unit": series.unit,
            "step": series.step,
            "period": m,
            "horizon": plan.horizon,
            "folds": len(folds),
            "start": start,
            "origin": last,
            "values": y[start : last + 1 + plan.horizon],
            "paths": {k: result.mean[k][-1] for k in methods},
            "abs": {k: np.mean(np.abs(result.error(k)), axis=0) for k in methods},
            "sabs": {k: scaled[k].mean(axis=0) for k in methods},
            "ssq": {k: squared[k].mean(axis=0) for k in methods},
        }

    # The worked example of the page, small enough to check by hand.
    tiny = np.array([3.0, 5.0, 4.0, 8.0, 6.0, 9.0])
    example = {
        "values": tiny,
        "naive": baselines.naive(tiny, 3),
        "snaive": baselines.seasonal_naive(tiny, 3, 3),
        "drift": baselines.drift(tiny, 3),
        "mean": baselines.rolling_mean(tiny, 3, 3),
        "scale": float(np.mean(np.abs(np.diff(tiny)))),
    }
    meta = artifacts.describe(*loaded)
    return {
        "part02": {
            "meta": meta,
            "methods": METHODS,
            "baselines": BASELINES,
            "series": page,
            "example": example,
        },
        "widgets/part02": {
            "meta": meta,
            "methods": METHODS,
            "baselines": BASELINES,
            "series": widget,
        },
    }
