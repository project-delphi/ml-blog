"""Part 7: what the errors still hold, and how many of them there really are.

Hourly air temperature in Jena, 2020, forecast from every hour, 1, 6 and 24 hours
ahead, by five methods:

- ``naive``, ``snaive``: the last value; the same hour yesterday;
- ``short``: a ridge on the last 2 hours, which knows nothing of the day;
- ``ridge``: Part 6's ridge on the last 24 hours, fed its own forecasts;
- ``sarima``: Part 6's SARIMA.

A made-up series whose true forecast is known checks the tools. Part 6's forecasts
show what overlap does to a comparison of two methods, and the station's 21
readings show errors that move together across series.
"""

from __future__ import annotations

import numpy as np

from .. import artifacts, cache, data, diagnostics, models, seeds
from ..models import LagModel
from ..synth import Spec, generate
from . import part06

STEPS = (1, 6, 24)
INITIAL = 24 * 60  # hours before the first origin
REFIT = 24 * 28  # hours between two fits
PERIOD = 24
SHOWN = 72  # lags of the widget
TESTED = 48  # lags of the page's tables
# Like Jena's temperature: a daily pattern, and noise that dies out slowly.
MADE_UP = Spec(n=24 * 366, period=PERIOD, level=10.0, season=0.35, noise=0.06, ar=0.97)
COMPARED = (("sarima", "trees_dir"), ("sarima", "ridge_rec"), ("ridge_rec", "snaive"))
DM_LAGS = (0, 6, 12, 24, 48)

LABELS = {
    "truth": "True model, made-up series",
    "naive": "Naive",
    "snaive": "Seasonal naive",
    "short": "Ridge, last 2 hours",
    "ridge": "Ridge, last 24 hours",
    "sarima": "SARIMA",
}


def lag_models() -> dict[str, LagModel]:
    """The two ridges: one that sees two hours, one that sees the day."""
    return {
        "short": LagModel(lags=2),
        "ridge": LagModel(lags=24, period=PERIOD, harmonics=2),
    }


def jena_errors() -> dict[str, np.ndarray]:
    """Forecast minus outcome from every hourly origin: origins by steps."""
    y = data.load("jena").y
    horizon, steps = max(STEPS), np.array(STEPS)
    origins = np.arange(INITIAL - 1, len(y) - horizon)  # last observed index
    actual = y[origins[:, None] + steps[None, :]]
    back = PERIOD * np.ceil(steps / PERIOD).astype(int)
    out = {
        "origins": origins,
        "naive": y[origins][:, None] - actual,
        "snaive": y[origins[:, None] + (steps - back)[None, :]] - actual,
    }
    for key, model in lag_models().items():
        f = np.empty(actual.shape)
        for i, o in enumerate(origins):
            train = y[: o + 1]
            if i % REFIT == 0:
                model.fit(train, horizon)
            f[i] = model.predict(train, horizon)[steps - 1]
        out[key] = f - actual
    f = np.empty(actual.shape)
    for first in range(0, len(origins), REFIT):
        block = origins[first : first + REFIT]
        end = block[0] + 1  # the weights see nothing after the block's first origin
        params = models.arima_params(
            y[end - part06.FIT_WINDOW : end], part06.ORDER, part06.SEASONAL
        )
        start = block[0] - part06.STATE_WINDOW
        every = models.arima_apply_every(
            y[start : block[-1] + 1], params, STEPS, part06.ORDER, part06.SEASONAL
        )
        f[first : first + REFIT] = every[block - start]
    out["sarima"] = f - actual
    return out


def truth_errors() -> np.ndarray:
    """The true model's errors on the made-up series: origins by steps."""
    series = generate(MADE_UP, "part07")
    steps = np.array(STEPS)
    origins = np.arange(INITIAL - 1, len(series.y) - max(STEPS))
    target = origins[:, None] + steps[None, :]
    # The signal, plus what is left of the latest departure from it.
    left = series.ar ** steps[None, :] * (series.y - series.signal)[origins][:, None]
    return series.signal[target] + left - series.y[target]


def theory(step: int, lag: int) -> float:
    """Autocorrelation of the true model's ``step``-ahead errors at ``lag``.

    The error is a sum of the last ``step`` shocks with weights ar^j, so two
    errors ``lag`` origins apart share ``step - lag`` shocks.
    """
    a = MADE_UP.ar
    if lag >= step:
        return 0.0
    return a**lag * (1 - a ** (2 * (step - lag))) / (1 - a ** (2 * step))


def describe(errors: np.ndarray) -> dict:
    """One forecast's errors: their size, and their autocorrelations.

    The band, the test, the largest bar and the count of independent errors all
    follow from ``acf``. The page and the widget both compute them from the stored
    autocorrelations, so that the two cannot disagree in a last digit.
    """
    return {
        "n": len(errors),
        "mae": float(np.mean(np.abs(errors))),
        "rmse": float(np.sqrt(np.mean(errors**2))),
        "bias": float(np.mean(errors)),
        "acf": diagnostics.acf(errors, SHOWN),
        # How many independent errors these are worth when their sizes are averaged.
        "worth_abs": diagnostics.effective_length(np.abs(errors), TESTED),
    }


def largest_lag(r: np.ndarray, first: int = 1, last: int = TESTED) -> int:
    """The lag, from ``first`` to ``last``, of the largest autocorrelation by size."""
    return first + int(np.argmax(np.abs(np.asarray(r, float)[first - 1 : last])))


def correction(errors: np.ndarray, lag: int) -> dict:
    """What one autocorrelation is worth, tried on errors it was not fitted to.

    The first half of the errors gives the autocorrelation r at ``lag``. In the
    second half, r times the error ``lag`` steps back is taken off each error.
    Theory: the mean squared error falls by the fraction r squared.
    """
    half = len(errors) // 2
    r = float(diagnostics.acf(errors[:half], lag)[-1])
    later = errors[half:]
    corrected = later[lag:] - r * later[:-lag]
    return {
        "lag": lag,
        "r": r,
        "promised": r**2,
        "got": 1 - float(np.mean(corrected**2) / np.mean(later[lag:] ** 2)),
    }


def compare(f: dict[str, np.ndarray], a: str, b: str) -> dict:
    """Two of Part 6's methods on the mean absolute error of each 48-hour forecast."""
    loss = {k: np.mean(np.abs(f[k] - f["actual"]), axis=1) for k in (a, b)}
    d = loss[a] - loss[b]
    return {
        "a": a,
        "b": b,
        "mean_a": float(loss[a].mean()),
        "mean_b": float(loss[b].mean()),
        "n": len(d),
        "acf": diagnostics.acf(d, 24),
        "worth": diagnostics.effective_length(d, 24),
        "by_lags": {
            str(lags): diagnostics.diebold_mariano(loss[a], loss[b], lags)
            for lags in DM_LAGS
        },
    }


def together(series: data.Series) -> dict:
    """How the errors of the station's 21 readings move together.

    Each reading is forecast a day ahead by the same hour yesterday, and its
    absolute errors are divided by their mean, so that every reading counts alike.
    """
    columns = {data.JENA_TARGET: series.y, **series.covariates}
    names = list(columns)
    table = np.column_stack([columns[name] for name in names])
    error = table[PERIOD:] - table[:-PERIOD]
    size = np.abs(error) / np.mean(np.abs(error), axis=0)
    corr_size = np.corrcoef(size, rowvar=False)
    corr_sign = np.corrcoef(error, rowvar=False)
    upper = np.triu_indices(len(names), 1)
    order = np.argsort(-corr_size[upper])
    pairs = [
        {
            "a": names[upper[0][i]],
            "b": names[upper[1][i]],
            "size": float(corr_size[upper][i]),
            "signed": float(corr_sign[upper][i]),
        }
        for i in (*order[:3], *order[-2:])
    ]
    return {
        "readings": len(names),
        "hours": len(size),
        "names": names,
        "mean_correlation": diagnostics.mean_correlation(size),
        "worth": diagnostics.effective_count_matrix(size),
        "above_half": float(np.mean(corr_size[upper] > 0.5)),
        "pairs": pairs,
    }


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    series = data.load("jena")
    key = cache.signature(
        STEPS, INITIAL, REFIT, PERIOD, jena_errors, lag_models, LagModel,
        models.season_position, models.arima_params, models.arima_apply_every,
        part06.FIT_WINDOW, part06.STATE_WINDOW, part06.ORDER, part06.SEASONAL,
        seeds.seed_for, seeds.BASE, cache.digest(series.y),
    )  # fmt: skip
    errors = cache.cached("part07", key, jena_errors)
    by = {k: errors[k] for k in LABELS if k != "truth"}
    by["truth"] = truth_errors()
    table = {
        key: {str(h): describe(by[key][:, j]) for j, h in enumerate(STEPS)}
        for key in LABELS
    }
    last = len(STEPS) - 1
    meta = artifacts.describe(series)
    f = part06.stored()
    setup = {
        "steps": list(STEPS),
        "origins": len(errors["origins"]),
        "shown": SHOWN,
        "tested": TESTED,
        "made_up": {"n": MADE_UP.n, "ar": MADE_UP.ar, "origins": len(by["truth"])},
        "spacing": part06.STEP,
        "horizon": part06.HORIZON,
    }
    page = {
        "meta": meta,
        "setup": setup,
        "labels": LABELS,
        "table": {
            k: {h: {f: v for f, v in row.items() if f != "acf"} for h, row in t.items()}
            for k, t in table.items()
        },
        "theory": {
            str(h): {"first": theory(h, 1), "last": theory(h, h - 1) if h > 1 else 0.0}
            for h in STEPS
        },
        # The largest bar of the one-step errors, and of the errors a day ahead
        # from the first lag at which two forecasts share no hour.
        "correction": {
            k: {
                str(STEPS[0]): correction(
                    by[k][:, 0], largest_lag(table[k][str(STEPS[0])]["acf"])
                ),
                str(STEPS[last]): correction(
                    by[k][:, last],
                    largest_lag(table[k][str(STEPS[last])]["acf"], first=STEPS[last]),
                ),
            }
            for k in LABELS
            if k != "truth"
        },
        "compare": {f"{a}-{b}": compare(f, a, b) for a, b in COMPARED},
        "compare_labels": part06.LABELS,
        "together": together(series),
    }
    widget = {
        "meta": meta,
        "labels": LABELS,
        "steps": list(STEPS),
        "lags": SHOWN,
        "by": {
            k: {h: {"n": row["n"], "acf": row["acf"]} for h, row in t.items()}
            for k, t in table.items()
        },
    }
    return {"part07": page, "widgets/part07": widget}
