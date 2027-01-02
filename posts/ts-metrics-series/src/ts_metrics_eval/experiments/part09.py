"""Part 9: one number for many series.

Three questions, each on a set of real series. Every series keeps its last
``horizon`` values for the test, and every method forecasts them once.

- **The rule.** The 359 weekly and 414 hourly series of the M4 competition, four
  cheap forecasts each. Five rules turn the errors into one number a method, and
  they do not crown the same method. A bootstrap over the series says how firm each
  verdict is.
- **Mostly zeros.** The monthly sales of 2,674 car parts, three quarters of them
  zero. The forecast of nothing has the lowest absolute error.
- **Short histories.** The yearly M4 series with 40 or more years before the test,
  cut to their last few years: what that does to a scaled error, and to the order
  of two methods.

The page and the widget both read the errors as they are stored, rounded, so a
count that the page prints is the count that the widget computes.
"""

from __future__ import annotations

import numpy as np

from .. import aggregate, artifacts, baselines, data, metrics

SEED = 2027  # of the bootstrap, here and in the widget
DRAWS = 1000
TOP = 10  # the largest series whose share of the total is reported
RULES = {
    "mean": "Mean",
    "median": "Median",
    "gmean": "Geometric mean of ratios to the naive",
    "rank": "Mean rank",
    "best": "Share of series won",
}
ERRORS = {"mae": "MAE", "scaled": "Scaled MAE"}

# ---------------------------------------------------------------- the rule


def seasonal(method):
    """A method that takes the season out first and puts it back after."""
    return lambda train, horizon, period: baselines.seasonally(
        method, train, horizon, period
    )


def plain(method):
    """A method that ignores the season."""
    return lambda train, horizon, period: method(train, horizon)


SETS = {
    "m4_weekly": {
        "label": "M4 weekly",
        "methods": {
            "naive": ("Naive", plain(baselines.naive)),
            "drift": ("Drift", plain(baselines.drift)),
            "ses": ("SES", plain(baselines.ses)),
            "theta": ("Theta", plain(baselines.theta)),
        },
    },
    "m4_hourly": {
        "label": "M4 hourly",
        "methods": {
            "naive": ("Naive", plain(baselines.naive)),
            "snaive": ("Seasonal naive", baselines.seasonal_naive),
            "ses": ("Seasonal SES", seasonal(baselines.ses)),
            "theta": ("Seasonal theta", seasonal(baselines.theta)),
        },
    },
}


def errors_of(collection: data.Collection, methods: dict) -> dict[str, np.ndarray]:
    """Each method's mean absolute error on each series, and each series' scale."""
    horizon, period = collection.horizon, collection.period
    mae = np.empty((len(collection), len(methods)))
    scale, length = np.empty(len(collection)), np.empty(len(collection), int)
    for i, y in enumerate(collection.series):
        y = np.asarray(y, float)
        train, test = y[:-horizon], y[-horizon:]
        for j, (_, method) in enumerate(methods.values()):
            mae[i, j] = metrics.mae(test, method(train, horizon, period))
        scale[i] = metrics.naive_scale(train, period)
        length[i] = len(train)
    return {"mae": mae, "scale": scale, "length": length}


def tables(stored: dict) -> dict[str, np.ndarray]:
    """The two tables of errors a rule can be applied to, from the stored numbers."""
    mae = np.array(stored["mae"], float)
    scale = np.array(stored["scale"], float)
    return {"mae": mae, "scaled": mae / scale[:, None]}


def verdicts(stored: dict) -> dict:
    """Every rule on both tables: the numbers, the order, and how firm it is."""
    out = {}
    for error, table in tables(stored).items():
        out[error] = {}
        for rule in RULES:
            summary = aggregate.summarise(table, rule, baseline=0)
            again = aggregate.bootstrap(table, rule, 0, draws=DRAWS, seed=SEED)
            winner = summary["order"][0]
            out[error][rule] = {
                **summary,
                "first": again["first"],
                "low": again["low"],
                "high": again["high"],
                "winner": stored["methods"][winner],
                "winner_first": float(again["first"][winner]),
            }
        # How much of the winner's summed error its largest series carry.
        best = out[error]["mean"]["order"][0]
        out[error]["top"] = aggregate.top_share(table[:, best], TOP)
        # The share of series on which each method has the highest error.
        out[error]["worst"] = aggregate.share_best(-table)
    return out


def both_worse(stored: dict, a: str, b: str) -> dict:
    """The arithmetic mean of the ratio of two methods' errors, each way round."""
    mae = np.array(stored["mae"], float)
    i, j = stored["methods"].index(a), stored["methods"].index(b)
    ratio = mae[:, i] / mae[:, j]
    return {
        "a": a,
        "b": b,
        "a_over_b": float(np.mean(ratio)),
        "b_over_a": float(np.mean(1 / ratio)),
        "geometric": float(np.exp(np.mean(np.log(ratio)))),
    }


# ------------------------------------------------------------- mostly zeros

TAU = 0.9  # the share of months a stock level should cover
ZEROS = {
    "zero": "Nothing",
    "naive": "Last month",
    "mean": "Mean of the history",
    "ses": "SES",
    "croston": "Croston",
    "quantile": "90% point of the history",
}


def zero_forecasts(train: np.ndarray, horizon: int) -> dict[str, np.ndarray]:
    """The six forecasts of one series of counts."""
    return {
        "zero": baselines.zero(train, horizon),
        "naive": baselines.naive(train, horizon),
        "mean": baselines.mean(train, horizon),
        "ses": baselines.ses(train, horizon, alpha=0.1),
        "croston": baselines.croston(train, horizon, alpha=0.1),
        # The smallest count that covers 90% of the months so far.
        "quantile": np.full(horizon, float(np.quantile(train, TAU, method="higher"))),
    }


def mostly_zeros(collection: data.Collection) -> dict:
    """Car parts: what each metric says of six forecasts, and where it is undefined."""
    horizon = collection.horizon
    sales = np.nan_to_num(np.array([np.asarray(y, float) for y in collection.series]))
    train, test = sales[:, :-horizon], sales[:, -horizon:]
    made = [zero_forecasts(row, horizon) for row in train]
    forecast = {key: np.array([f[key] for f in made]) for key in ZEROS}

    by_series = np.stack(
        [np.abs(test - forecast[key]).mean(axis=1) for key in ZEROS], axis=1
    )
    won = aggregate.share_best(by_series)
    methods = {}
    for j, key in enumerate(ZEROS):
        f = forecast[key]
        at_limit = (np.abs(test - f) > 0) & ((test == 0) | (f == 0))
        methods[key] = {
            "mae": float(np.abs(test - f).mean()),
            "won": float(won[j]),
            "rmse": float(np.sqrt(((test - f) ** 2).mean())),
            "pinball": metrics.pinball(test, f, TAU),
            "total": float(f.sum()),
            "covered": float((test <= f).mean()),
            # sMAPE is 200% wherever exactly one of the two numbers is zero.
            "smape_200": float(at_limit.mean()),
        }
    step = np.abs(np.diff(train, axis=1)).mean(axis=1)
    return {
        "series": len(sales),
        "months": sales.shape[1],
        "horizon": horizon,
        "tau": TAU,
        "labels": ZEROS,
        "zero_share": float((sales == 0).mean()),
        "mean_demand": float(sales.mean()),
        "largest": float(sales.max()),
        "median_zero": float((np.median(train, axis=1) == 0).mean()),
        "demand": float(test.sum()),
        "methods": methods,
        # MAPE divides by the outcome.
        "mape_defined": float((test != 0).mean()),
        "mape_no_month": int(((test != 0).sum(axis=1) == 0).sum()),
        # A scaled error divides by the mean step of the history.
        "scale_zero": int((step == 0).sum()),
    }


# ----------------------------------------------------------- short histories

LONG = 40  # years before the test that a series needs to be cut
KEPT = (6, 8, 13, 20, 40, None)  # years kept; None keeps them all
GROUPS = ((13, 19), (20, 28), (29, 39), (40, None))  # real lengths of history
TRIO = {"naive": baselines.naive, "drift": baselines.drift, "theta": baselines.theta}


def against_naive(mae: np.ndarray) -> dict:
    """Geometric mean of each method's error relative to the naive forecast."""
    value = aggregate.geometric_mean_relative(mae, 0)
    return {key: float(v) for key, v in zip(TRIO, value)}


def trio_errors(series: list[np.ndarray], horizon: int, kept: int | None) -> np.ndarray:
    """The three methods' errors, with the history cut to its last ``kept`` values."""
    out = np.empty((len(series), len(TRIO)))
    for i, y in enumerate(series):
        train, test = y[:-horizon], y[-horizon:]
        train = train if kept is None else train[-kept:]
        for j, method in enumerate(TRIO.values()):
            out[i, j] = metrics.mae(test, method(train, horizon))
    return out


def short_histories(collection: data.Collection) -> dict:
    """Yearly series: the score and the ranking as the history gets shorter."""
    horizon = collection.horizon
    series = [np.asarray(y, float) for y in collection.series]
    length = np.array([len(y) - horizon for y in series])
    long = [y for y, n in zip(series, length) if n >= LONG]

    whole = np.array([metrics.naive_scale(y[:-horizon]) for y in long])
    cut = {}
    for kept in KEPT:
        mae = trio_errors(long, horizon, kept)
        # The naive forecast does not change with the cut, so its error does not.
        # Its scaled error does: the scale is the mean step of the years kept.
        scale = np.array(
            [
                metrics.naive_scale(
                    y[:-horizon] if kept is None else y[-horizon - kept : -horizon]
                )
                for y in long
            ]
        )
        with np.errstate(divide="ignore"):
            scaled = mae[:, 0] / scale
        defined = np.isfinite(scaled)
        cut["all" if kept is None else str(kept)] = {
            "against": against_naive(mae),
            "scaled_mean": float(scaled[defined].mean()),
            "scaled_median": float(np.median(scaled[defined])),
            "scaled_largest": float(scaled[defined].max()),
            # The typical step of the years kept, against that of all the years.
            "step_ratio": float(np.median(scale / whole)),
            "undefined": int((~defined).sum()),
        }

    everything = trio_errors(series, horizon, None)
    real = {}
    for low, high in GROUPS:
        rows = (length >= low) & (length <= (high or length.max()))
        real[f"{low}-{high or ''}"] = {
            "low": low,
            "high": high,
            "series": int(rows.sum()),
            "against": against_naive(everything[rows]),
        }
    return {
        "series": len(series),
        "horizon": horizon,
        "shortest": int(length.min()),
        "median": float(np.median(length)),
        "longest": int(length.max()),
        "long": len(long),
        "long_from": LONG,
        "kept": ["all" if k is None else str(k) for k in KEPT],
        "cut": cut,
        "all": against_naive(everything),
        "real": real,
    }


# ------------------------------------------------------------------- build


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    loaded = {name: data.load_collection(name) for name in SETS}
    parts, yearly = data.load_collection("car_parts"), data.load_collection("m4_yearly")
    meta = artifacts.describe(*loaded.values(), parts, yearly)

    sets, rules, facts = {}, {}, {}
    for name, setting in SETS.items():
        collection = loaded[name]
        found = errors_of(collection, setting["methods"])
        # Rounded as the file will hold them, and every summary is taken from that.
        stored = artifacts.clean(
            {
                "label": setting["label"],
                "series": len(collection),
                "horizon": collection.horizon,
                "period": collection.period,
                "step": collection.step,
                "methods": list(setting["methods"]),
                "labels": {k: label for k, (label, _) in setting["methods"].items()},
                "mae": found["mae"],
                "scale": found["scale"],
            }
        )
        sets[name] = stored
        rules[name] = verdicts(stored)
        level = np.array(
            [np.abs(np.asarray(y, float)).mean() for y in collection.series]
        )
        facts[name] = {
            "label": setting["label"],
            "series": len(collection),
            "horizon": collection.horizon,
            "step": collection.step,
            "labels": stored["labels"],
            "methods": stored["methods"],
            "shortest": int(found["length"].min()),
            "longest": int(found["length"].max()),
            "smallest_level": float(level.min()),
            "largest_level": float(level.max()),
        }

    page = {
        "meta": meta,
        "draws": DRAWS,
        "top": TOP,
        "rule_labels": RULES,
        "error_labels": ERRORS,
        "sets": facts,
        "rules": rules,
        "ratio": both_worse(sets["m4_weekly"], "drift", "naive"),
        "zeros": mostly_zeros(parts),
        "short": short_histories(yearly),
    }
    widget = {
        "meta": meta,
        "seed": SEED,
        "draws": DRAWS,
        "top": TOP,
        "rules": RULES,
        "errors": ERRORS,
        "sets": sets,
    }
    return {"part09": page, "widgets/part09": widget}
