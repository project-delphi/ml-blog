"""Part 11: project a portfolio of ten stocks, and score the projections.

Twenty years of daily prices, 2007 to 2026. The portfolio puts a tenth of the money
in each of ten stocks at an origin and holds them. Its gross return over H trading
days is the mean of the ten stocks' gross returns.

The model: daily log returns of the ten stocks are independent draws from one
normal distribution with mean vector mu and covariance Sigma. Then the H-day log
returns are N(H mu, H Sigma), the ten gross returns are jointly log-normal, and the
portfolio's return is the mean of them. That mean has no closed form, so every
forecast is an ensemble: DRAWS draws from the model.

What differs between the forecasts is which earlier days give mu and Sigma:

- ``all``: every day before the origin;
- ``one``: the last year (252 days);
- ``mixed``: mu from every day, Sigma from the last year;
- ``independent``: as ``one``, with the correlations between stocks set to zero;
- ``bootstrap``: no normal distribution at all. H earlier days are drawn with
  replacement and their return vectors added up.

Origins are 21 trading days apart from the end of the first year, and each is
scored one month, one quarter and one year later.

The ten stocks are the largest of the S&P 500 at the end of 2006, before the first
price in the data. A second portfolio, of the ten largest at the end of 2026 that
were listed throughout, shows what choosing with hindsight does.
"""

from __future__ import annotations

import numpy as np

from .. import artifacts, cache, data, metrics
from ..seeds import rng

INITIAL = 252  # trading days before the first origin
STEP = 21  # trading days between origins
YEAR = 252
HORIZONS = {"month": 21, "quarter": 63, "year": 252}
DRAWS = 4000
LEVELS = (0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95)  # quantiles kept per forecast
INTERVALS = (0.5, 0.8, 0.9)  # central intervals that the kept quantiles give
BINS = 10

LABELS = {
    "all": "All earlier days",
    "one": "The last year",
    "mixed": "Mean from all days, covariance from the last year",
    "independent": "The last year, stocks independent",
    "bootstrap": "Earlier days drawn again",
}


def estimate(
    returns: np.ndarray, origin: int, kind: str
) -> tuple[np.ndarray, np.ndarray]:
    """Mean vector and covariance of daily log returns, from days before the origin.

    ``returns[d]`` is the log return of day d + 1 over day d, so the returns known
    at the origin (a price index) are ``returns[:origin]``.
    """
    past = returns[:origin]
    recent = past[-YEAR:]
    if kind == "all":
        return past.mean(axis=0), np.cov(past, rowvar=False)
    if kind == "one":
        return recent.mean(axis=0), np.cov(recent, rowvar=False)
    if kind == "mixed":
        return past.mean(axis=0), np.cov(recent, rowvar=False)
    if kind == "independent":
        return recent.mean(axis=0), np.diag(recent.var(axis=0, ddof=1))
    raise ValueError(kind)


def portfolio(log_returns: np.ndarray) -> np.ndarray:
    """Gross return of equal money in each stock, from the stocks' log returns."""
    return np.exp(log_returns).mean(axis=-1)


def ensemble(
    returns: np.ndarray, origin: int, horizon: int, kind: str, normals: np.ndarray
) -> np.ndarray:
    """Draws of the portfolio's gross return ``horizon`` days after the origin."""
    if kind == "bootstrap":
        gen = rng("part11", "bootstrap", origin, horizon)
        days = gen.integers(0, origin, size=(len(normals), horizon))
        return portfolio(returns[days].sum(axis=1))
    mu, sigma = estimate(returns, origin, kind)
    root = np.linalg.cholesky(sigma)
    return portfolio(horizon * mu + np.sqrt(horizon) * normals @ root.T)


def forecasts(stocks: dict[str, str]) -> dict[str, np.ndarray]:
    """Every forecast's quantiles, PIT and CRPS, and every outcome.

    Returns arrays indexed [model, horizon, origin(, level)].
    """
    prices = data.load_prices(stocks).close
    returns = np.diff(np.log(prices), axis=0)
    last = len(prices) - 1
    origins = np.arange(INITIAL, last - max(HORIZONS.values()) + 1, STEP)
    shape = (len(LABELS), len(HORIZONS), len(origins))
    out = {
        "origins": origins,
        "outcome": np.empty(shape[1:]),
        "quantiles": np.empty((*shape, len(LEVELS))),
        "pit": np.empty(shape),
        "crps": np.empty(shape),
        "mean": np.empty(shape),
    }
    for j, horizon in enumerate(HORIZONS.values()):
        for k, origin in enumerate(origins):
            outcome = float(np.mean(prices[origin + horizon] / prices[origin]))
            out["outcome"][j, k] = outcome
            # The same normal draws for every model: what differs is the model.
            normals = rng("part11", origin, horizon).standard_normal(
                (DRAWS, prices.shape[1])
            )
            for i, kind in enumerate(LABELS):
                draws = ensemble(returns, origin, horizon, kind, normals)
                y = np.array([outcome])
                out["quantiles"][i, j, k] = np.quantile(draws, LEVELS)
                out["pit"][i, j, k] = metrics.pit_samples(
                    y, draws[None, :], np.zeros(1)
                )[0]
                out["crps"][i, j, k] = metrics.crps_samples(y, draws[None, :])
                out["mean"][i, j, k] = draws.mean()
    return out


def wealth(stocks: dict[str, str]) -> dict:
    """One unit of money split over the stocks on the first day and never touched."""
    prices = data.load_prices(stocks)
    path = np.mean(prices.close / prices.close[0], axis=1)
    month_ends = [
        i
        for i in range(len(prices.days))
        if i == len(prices.days) - 1 or prices.days[i][:7] != prices.days[i + 1][:7]
    ]
    years = (len(prices) - 1) / YEAR
    return {
        "days": [prices.days[i] for i in month_ends],
        "value": path[month_ends],
        "final": float(path[-1]),
        "yearly": float(path[-1] ** (1 / years) - 1),
        "lowest": float(path.min()),
        "lowest_day": prices.days[int(path.argmin())],
    }


def score(f: dict[str, np.ndarray], i: int, j: int) -> dict:
    """One model at one horizon, over all origins."""
    q, y, pit = f["quantiles"][i, j], f["outcome"][j], f["pit"][i, j]
    at = {level: q[:, LEVELS.index(level)] for level in LEVELS}
    out = {
        "crps": float(100 * f["crps"][i, j].mean()),  # percentage points
        "bias": float(100 * np.mean(at[0.5] - y)),
        "pit": metrics.pit_histogram(pit, BINS),
        "below_median": float(np.mean(y < at[0.5])),
    }
    for level in INTERVALS:
        lower, upper = at[round((1 - level) / 2, 3)], at[round((1 + level) / 2, 3)]
        out[str(level)] = {
            "coverage": metrics.coverage(y, lower, upper),
            "width": float(100 * metrics.width(lower, upper)),
            "below": float(np.mean(y < lower)),
            "above": float(np.mean(y > upper)),
        }
    return out


def table(f: dict[str, np.ndarray]) -> dict:
    """Every model at every horizon."""
    return {
        kind: {name: score(f, i, j) for j, name in enumerate(HORIZONS)}
        for i, kind in enumerate(LABELS)
    }


def worst(f: dict[str, np.ndarray], days: list[str], kind: str, name: str) -> dict:
    """The origin where the outcome fell lowest in the forecast of one model."""
    i, j = list(LABELS).index(kind), list(HORIZONS).index(name)
    k = int(np.argmin(f["pit"][i, j]))
    q = f["quantiles"][i, j, k]
    return {
        "day": days[f["origins"][k]],
        "outcome": float(f["outcome"][j, k] - 1),
        "median": float(q[LEVELS.index(0.5)] - 1),
        "low": float(q[LEVELS.index(0.1)] - 1),  # the 80% interval
        "high": float(q[LEVELS.index(0.9)] - 1),
        "index": k,
        "pit": float(f["pit"][i, j, k]),
    }


def build() -> dict[str, dict]:
    """Run the part. Returns its two artifacts."""
    prices = data.load_prices(data.STOCKS_2006)
    hindsight = data.load_prices(data.STOCKS_2026)
    settings = (INITIAL, STEP, HORIZONS, DRAWS, LEVELS, tuple(LABELS), prices.days[-1])
    code = (forecasts, ensemble, estimate, portfolio, metrics)
    sets = {"chosen": data.STOCKS_2006, "hindsight": data.STOCKS_2026}
    f = {
        name: cache.cached(
            f"part11-{name}",
            cache.signature(settings, *code, tuple(stocks), float(p.close.sum())),
            lambda stocks=stocks: forecasts(stocks),
        )
        for (name, stocks), p in zip(sets.items(), (prices, hindsight), strict=True)
    }
    origins = f["chosen"]["origins"]
    days = prices.days
    span = len(days) - 1 - INITIAL
    meta = artifacts.describe(prices)
    page = {
        "meta": meta,
        "labels": LABELS,
        "setup": {
            "days": len(days),
            "first_day": days[0],
            "last_day": days[-1],
            "initial": INITIAL,
            "step": STEP,
            "draws": DRAWS,
            "origins": len(origins),
            "first_origin": days[origins[0]],
            "last_origin": days[origins[-1]],
            "horizons": HORIZONS,
            # Outcomes that share no day: the span of the test, over the horizon.
            "separate": {name: int(span // h) for name, h in HORIZONS.items()},
        },
        "stocks": {name: list(stocks.values()) for name, stocks in sets.items()},
        "wealth": {name: wealth(stocks) for name, stocks in sets.items()},
        "table": {name: table(f[name]) for name in sets},
        "outcome": {
            name: {
                h: {
                    "mean": float(np.mean(f[name]["outcome"][j] - 1)),
                    "worst": float(np.min(f[name]["outcome"][j] - 1)),
                    "best": float(np.max(f[name]["outcome"][j] - 1)),
                    "losses": float(np.mean(f[name]["outcome"][j] < 1)),
                }
                for j, h in enumerate(HORIZONS)
            }
            for name in sets
        },
        "worst": {
            kind: {h: worst(f["chosen"], days, kind, h) for h in HORIZONS}
            for kind in LABELS
        },
    }
    # The widget gets portfolio-level numbers only: per origin and horizon, seven
    # quantiles of each forecast, the outcome, and where the outcome fell.
    widget = {
        "meta": meta,
        "labels": LABELS,
        "horizons": HORIZONS,
        "levels": list(LEVELS),
        "days": [days[o] for o in origins],
        "outcome": f["chosen"]["outcome"] - 1,
        "quantiles": {
            kind: f["chosen"]["quantiles"][i] - 1 for i, kind in enumerate(LABELS)
        },
        "pit": {kind: f["chosen"]["pit"][i] for i, kind in enumerate(LABELS)},
        "crps": {kind: 100 * f["chosen"]["crps"][i] for i, kind in enumerate(LABELS)},
    }
    return {"part11": page, "widgets/part11": widget}
