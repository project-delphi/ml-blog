"""Part 8: what the model was allowed to know, and the scale it is scored on.

Inputs. Jena's temperature 6 hours ahead, by a ridge with four sets of inputs:

- ``own``: the temperature's last 24 hours, and the hour of the day;
- ``past``: and four other readings at the origin;
- ``future``: and the same four readings at the hour being forecast;
- ``alias``: and the potential temperature at the hour being forecast, which is
  the temperature under another name.

Nobody has the last two at the origin. ``assert_future_blind`` tells them apart.

Scale. Three series are modelled on a Box-Cox scale, one step ahead, and brought
back plainly (which gives a median) or with the correction (which gives a mean).
"""

from __future__ import annotations

import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .. import artifacts, data, models, splits, synth, transforms
from ..synth import Spec, generate
from . import part06

# ------------------------------------------------------------------- inputs

H = 6  # hours ahead
PERIOD = 24
LAGS = 24
OTHERS = ("p (mbar)", "rh (%)", "wv (m/s)", "SWDR (W/m²)")
OTHER_NAMES = ("air pressure", "relative humidity", "wind speed", "sunlight")
ALIAS = "Tpot (K)"
SETS = {
    "own": {"label": "The temperature's last 24 hours", "origin": (), "target": ()},
    "past": {
        "label": "… and four other readings, at the origin",
        "origin": OTHERS,
        "target": (),
    },
    "future": {
        "label": "… and the four readings, at the hour being forecast",
        "origin": (),
        "target": OTHERS,
    },
    "alias": {
        "label": "… and the potential temperature, at the hour being forecast",
        "origin": (),
        "target": (ALIAS,),
    },
}
CHECKED_AT = 24 * 200  # the origin of the blindness check


def jena_table() -> tuple[np.ndarray, list[str], data.Series]:
    """The station's readings: one row per hour, the temperature first."""
    series = data.load("jena")
    names = [data.JENA_TARGET, *series.covariates]
    return np.column_stack([series.y, *series.covariates.values()]), names, series


def rows(table: np.ndarray, names: list[str], s: np.ndarray, which: str) -> np.ndarray:
    """Inputs of the forecasts made at times ``s`` for the hour ``s + H``."""
    y = table[:, 0]
    columns = [y[s - k] for k in range(LAGS)]
    columns += [table[s, names.index(n)] for n in SETS[which]["origin"]]
    # Reads the table H hours after the origin: the leak of two of the sets.
    columns += [table[s + H, names.index(n)] for n in SETS[which]["target"]]
    position = models.season_position(s + H, PERIOD, 2)
    return np.hstack([np.column_stack(columns), position])


def fit(table: np.ndarray, names: list[str], origin: int, which: str):
    """Fit on the rows whose outcome is known at the origin."""
    s = np.arange(LAGS - 1, origin - H + 1)
    splits.assert_labels_known(s + H, origin)
    model = make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    return model.fit(rows(table, names, s, which), table[s + H, 0])


def input_forecasts(table: np.ndarray, names: list[str]) -> dict[str, np.ndarray]:
    """Each set's forecasts from Part 6's origins, fitted again every four weeks."""
    origins = np.arange(part06.INITIAL - 1, len(table) - part06.HORIZON, part06.STEP)
    out = {"origins": origins, "actual": table[origins + H, 0]}
    back = PERIOD * int(np.ceil(H / PERIOD))
    out["snaive"] = table[origins + H - back, 0]  # the same hour yesterday
    for which in SETS:
        f = np.empty(len(origins))
        for i, o in enumerate(origins):
            if i % part06.REFIT == 0:
                model = fit(table, names, o, which)
            f[i] = model.predict(rows(table, names, np.array([o]), which))[0]
        out[which] = f
    return out


def blind(table: np.ndarray, names: list[str], which: str) -> dict:
    """Does the forecast stay put when every reading after the origin changes?"""

    def forecast(changed: np.ndarray, origin: int) -> np.ndarray:
        model = fit(changed, names, origin, which)
        return model.predict(rows(changed, names, np.array([origin]), which))

    try:
        splits.assert_future_blind(forecast, table, CHECKED_AT, 1, "part08", which)
    except splits.LeakageError as error:
        return {"passes": False, "message": str(error)}
    return {"passes": True, "message": ""}


def inputs() -> dict:
    """The first half of the part: four sets of inputs, scored and checked."""
    table, names, series = jena_table()
    f = input_forecasts(table, names)
    error = {k: f[k] - f["actual"] for k in (*SETS, "snaive")}
    mae = {k: float(np.mean(np.abs(e))) for k, e in error.items()}
    return {
        "series": series,
        "page": {
            "hours": H,
            "origins": len(f["origins"]),
            "labels": {k: v["label"] for k, v in SETS.items()},
            "others": list(OTHER_NAMES),
            "mae": mae,
            "against_own": {k: mae[k] / mae["own"] - 1 for k in SETS},
            "blind": {k: blind(table, names, k) for k in SETS},
            "correlation": {
                "alias": float(
                    np.corrcoef(table[:, 0], table[:, names.index(ALIAS)])[0, 1]
                ),
                "others": {
                    name: float(
                        np.corrcoef(table[:, 0], table[:, names.index(n)])[0, 1]
                    )
                    for n, name in zip(OTHERS, OTHER_NAMES)
                },
            },
        },
    }


# -------------------------------------------------------------------- scale

LAMBDAS = (0.0, 0.25, 0.5, 0.75, 1.0)
# On the log scale: a level of 4 and shocks of sd 0.4 that carry over.
MADE_UP = Spec(n=600, period=1, level=4.0, noise=0.1, ar=0.6)
SERIES = {
    "lynx": {"label": "Lynx", "initial": 60, "p": 2},
    "airpassengers": {"label": "Air passengers", "initial": 72, "p": 13},
    "made_up": {"label": "Made-up series", "initial": 240, "p": 2},
}
# The widget scores the forecasts from its file. Five digits of a forecast on a
# log scale move a mean absolute error in its fourth digit; eight do not.
DIGITS = {"widgets/part08": 8}
WAYS = {
    "scale": "Left on the model's scale",
    "plain": "Brought back",
    "corrected": "Brought back and corrected",
}


def made_up() -> tuple[np.ndarray, synth.Synthetic]:
    """A series that is exactly log-normal one step ahead, and its log."""
    log = generate(MADE_UP, "part08")
    return np.exp(log.y), log


def one_step(y: np.ndarray, initial: int, p: int, lam: float) -> dict[str, np.ndarray]:
    """One-step forecasts on the Box-Cox scale: mean and sd at each origin."""
    w = transforms.forward(y, lam)
    origins = np.arange(initial - 1, len(y) - 1)
    mu, sd = np.empty(len(origins)), np.empty(len(origins))
    for i, o in enumerate(origins):
        forecast, spread = models.ar_least_squares(w[: o + 1], 1, p)
        mu[i], sd[i] = forecast[0], spread
    return {"mu": mu, "sd": sd}


def first_target(series: data.Series | None, initial: int) -> dict:
    """What the first forecast is for: a year, a month, or a step number."""
    if series is None:
        return {"kind": "step", "at": initial + 1}
    year, _, month = series.start.partition("-")
    if series.step == "month":
        at = int(month) - 1 + initial
        return {"kind": "month", "at": [int(year) + at // 12, at % 12 + 1]}
    return {"kind": "year", "at": int(year) + initial}


def score(actual: np.ndarray, forecast: np.ndarray) -> dict:
    """Four summaries of one set of forecasts."""
    error = forecast - actual
    return {
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error**2))),
        "bias": float(np.mean(error)),
        "above": float(np.mean(actual > forecast)),
    }


def ways(actual: np.ndarray, mu: np.ndarray, sd: np.ndarray, lam: float) -> dict:
    """The same forecasts scored three ways."""
    return {
        "scale": score(transforms.forward(actual, lam), mu),
        "plain": score(actual, transforms.inverse(mu, lam)),
        "corrected": score(actual, transforms.inverse_mean(mu, sd, lam)),
    }


def scale() -> dict:
    """The second half of the part: three series, five transforms, three scorings."""
    loaded = {name: data.load(name) for name in ("lynx", "airpassengers")}
    y_made, log = made_up()
    values = {"lynx": loaded["lynx"].y, "airpassengers": loaded["airpassengers"].y}
    values["made_up"] = y_made
    page, widget = {}, {}
    for name, setting in SERIES.items():
        y = values[name]
        origins = np.arange(setting["initial"] - 1, len(y) - 1)
        # Scored as the widget's file holds them: the widget computes the same
        # scores from that file, and the two must agree to the last digit.
        digits = DIGITS["widgets/part08"]
        actual = artifacts.stored(y[origins + 1], digits)
        by_lam, stored = {}, {}
        for lam in LAMBDAS:
            f = one_step(y, setting["initial"], setting["p"], lam)
            f = {key: artifacts.stored(v, digits) for key, v in f.items()}
            by_lam[f"{lam:g}"] = {
                "sd": float(np.mean(f["sd"])),
                **ways(actual, f["mu"], f["sd"], lam),
            }
            stored[f"{lam:g}"] = f
        page[name] = {
            "label": setting["label"],
            "n": len(y),
            "origins": len(origins),
            "p": setting["p"],
            "level": float(np.mean(actual)),
            "by": by_lam,
        }
        widget[name] = {
            "label": setting["label"],
            "unit": loaded[name].unit if name in loaded else "units",
            "first": first_target(loaded.get(name), setting["initial"]),
            "actual": actual,
            "by": stored,
        }
    # The made-up series with its true model, where the right answer is known.
    origins = np.arange(SERIES["made_up"]["initial"] - 1, len(y_made) - 1)
    truth = np.array([synth.oracle(log, o, 1) for o in origins])[:, :, 0]
    sigma = float(truth[0, 1])
    page["made_up"]["truth"] = {
        "sd": sigma,
        "mean_over_median": float(np.exp(sigma**2 / 2)),
        **ways(y_made[origins + 1], truth[:, 0], truth[:, 1], 0.0),
    }
    return {"loaded": loaded, "page": page, "widget": widget}


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    first, second = inputs(), scale()
    meta = artifacts.describe(first["series"], *second["loaded"].values())
    page = {
        "meta": meta,
        "inputs": first["page"],
        "lambdas": list(LAMBDAS),
        "ways": WAYS,
        "scale": second["page"],
    }
    widget = {
        "meta": meta,
        "lambdas": list(LAMBDAS),
        "ways": WAYS,
        "series": second["widget"],
    }
    return {"part08": page, "widgets/part08": widget}
