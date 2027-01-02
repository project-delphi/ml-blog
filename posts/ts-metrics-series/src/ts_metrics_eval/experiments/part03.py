"""Part 3: what each point metric rewards, and where percentage errors break.

1. One number for a whole series. For the lynx counts and the Melbourne lows, the
   constant forecast that each of MAE, RMSE, MAPE and sMAPE likes best.
2. Three point forecasts from one forecast distribution. An AR(2) on the log of the
   lynx counts gives a log-normal forecast one year ahead; its median, its mean and
   the point that MAPE asks for are scored by MAE, RMSE and MAPE.
3. The unit. The same naive forecasts of the Melbourne lows, scored in degrees
   Celsius, Fahrenheit and kelvin.
"""

from __future__ import annotations

import numpy as np

from .. import artifacts, data, metrics, models, splits

GRID = 2001  # constant forecasts tried between the lowest and the highest value


def constants(y: np.ndarray) -> dict:
    """Score every constant forecast on a grid and find each metric's favourite."""
    grid = np.unique(
        np.concatenate([np.linspace(y.min(), y.max(), GRID), np.unique(y)])
    )
    scores = {
        "mae": np.array([metrics.mae(y, np.full_like(y, c)) for c in grid]),
        "rmse": np.array([metrics.rmse(y, np.full_like(y, c)) for c in grid]),
        "mape": np.array([metrics.mape(y, np.full_like(y, c)) for c in grid]),
        "smape": np.array([metrics.smape(y, np.full_like(y, c)) for c in grid]),
    }
    best = {name: float(grid[np.argmin(values)]) for name, values in scores.items()}
    # Two of the favourites are known exactly: MAE is lowest at the median and RMSE
    # at the mean. The grid agrees to its resolution; the exact values are reported.
    assert abs(best["rmse"] - np.mean(y)) <= (y.max() - y.min()) / (GRID - 1)
    assert metrics.mae(y, np.full_like(y, np.median(y))) <= scores["mae"].min() + 1e-9
    best["mae"], best["rmse"] = float(np.median(y)), float(np.mean(y))
    lowest = {name: float(np.min(values)) for name, values in scores.items()}
    lowest["rmse"] = metrics.rmse(y, np.full_like(y, np.mean(y)))
    return {
        "median": float(np.median(y)),
        "mean": float(np.mean(y)),
        "best": best,
        "lowest": lowest,
        "zeros": int(np.sum(y == 0)),
        # Share of the values that are no larger than the forecast MAPE likes best.
        "share_below_mape": float(np.mean(y <= best["mape"])),
        # What each favourite costs under every metric.
        "cross": {
            chosen: {
                name: float(score(y, np.full_like(y, best[chosen])))
                for name, score in (
                    ("mae", metrics.mae),
                    ("rmse", metrics.rmse),
                    ("mape", metrics.mape),
                    ("smape", metrics.smape),
                )
            }
            for chosen in scores
        },
    }


def three_points(y: np.ndarray, first: int = 60) -> dict:
    """Median, mean and MAPE point of a log-normal forecast, under three metrics."""
    points = {"low": [], "median": [], "mean": []}
    actual, sds = [], []
    for fold in splits.rolling_origin(len(y), 1, initial=first):
        train = y[fold.train]
        ahead, sd = models.ar_least_squares(np.log(train), 1, 2)
        mu = float(ahead[0])
        # For log Y normal with mean mu and sd s: the median of Y is exp(mu), its
        # mean exp(mu + s^2/2), and E|Y - c|/Y is smallest at c = exp(mu - s^2).
        points["median"].append(np.exp(mu))
        points["mean"].append(np.exp(mu + sd**2 / 2))
        points["low"].append(np.exp(mu - sd**2))
        actual.append(y[fold.test][0])
        sds.append(sd)
    actual = np.array(actual)
    table = {
        name: {
            "mae": metrics.mae(actual, np.array(f)),
            "rmse": metrics.rmse(actual, np.array(f)),
            "mape": metrics.mape(actual, np.array(f)),
            "bias": float(np.mean(np.array(f) - actual)),
            # Share of outcomes above the stated point: a half for a true median.
            "above": float(np.mean(actual > np.array(f))),
        }
        for name, f in points.items()
    }
    return {
        "folds": len(actual),
        "sd": float(np.mean(sds)),
        "table": table,
        "winner": {
            metric: min(table, key=lambda name: table[name][metric])
            for metric in ("mae", "rmse", "mape")
        },
    }


def units(y: np.ndarray, period: int) -> dict:
    """Score one set of naive forecasts after changing the unit of the series."""
    scales = {
        "celsius": lambda c: c,
        "fahrenheit": lambda c: c * 9 / 5 + 32,
        "kelvin": lambda c: c + 273.15,
    }
    out = {}
    for name, convert in scales.items():
        z = convert(y)
        actual, forecast = z[1:], z[:-1]
        nonzero = actual != 0
        out[name] = {
            "mae": metrics.mae(actual, forecast),
            "rmse": metrics.rmse(actual, forecast),
            "mape": metrics.mape(actual, forecast),
            "mape_nonzero": metrics.mape(actual[nonzero], forecast[nonzero]),
            "smape": metrics.smape(actual, forecast),
            "mase": metrics.mase(actual, forecast, z, period),
            "zeros": int(np.sum(actual == 0)),
            "lowest": float(z.min()),
        }
    return out


def distribution(y: np.ndarray) -> dict:
    """The values of a series without their order: each value and how often."""
    values, counts = np.unique(y, return_counts=True)
    return {"values": values, "counts": counts}


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    lynx, melbourne = data.load("lynx"), data.load("melbourne")
    meta = artifacts.describe(lynx, melbourne)
    series = {
        "lynx": {"label": "Lynx", "unit": lynx.unit, "n": len(lynx)},
        "melbourne": {"label": "Melbourne lows", "unit": "°C", "n": len(melbourne)},
    }
    page = {
        "meta": meta,
        "series": series,
        "constant": {"lynx": constants(lynx.y), "melbourne": constants(melbourne.y)},
        "points": three_points(lynx.y),
        "units": units(melbourne.y, melbourne.period),
    }
    widget = {
        "meta": meta,
        "series": {
            "lynx": {
                **series["lynx"],
                **distribution(lynx.y),
                "bins": 24,
                "step": 1,
                **{k: page["constant"]["lynx"][k] for k in ("median", "mean", "best")},
            },
            "melbourne": {
                **series["melbourne"],
                **distribution(melbourne.y),
                "bins": 27,
                "step": 0.1,
                **{
                    k: page["constant"]["melbourne"][k]
                    for k in ("median", "mean", "best")
                },
            },
        },
    }
    return {"part03": page, "widgets/part03": widget}
