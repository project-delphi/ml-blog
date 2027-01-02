"""Monthly stock returns: rows in time order, walk-forward splits, and a zoo of noise.

Row t holds what an investor knew at the end of month t. Four tasks share the rows:

* ``ff-direction``: will the market beat Treasury bills next month?
* ``ff-forecast``: by how much, in percent?
* ``ff-annual``: by how much over the next twelve months? Neighbouring rows share eleven
  months of their outcomes, which is what makes random folds leak.
* ``ff-explain``: an industry's return from the factor returns of the *same* month. It is
  not a forecast. It is the control that shows what the methods do when there is signal.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from scipy.stats import norm

from . import data, glm, metrics
from .features import Prepare
from .splits import folds, purged_folds, walk_forward
from .sweeps import Draw, Piece, generator

FIRST = 240  # months of history before the first forecast
STEP = 24  # months between refits
LOOK_BACK = 12  # months that the slowest feature looks back
BASE = {"ff-direction": 6, "ff-forecast": 6, "ff-annual": 6, "ff-explain": 6}
FACTORS = ("MKT", "SMB", "HML", "RMW", "CMA", "MOM")


@lru_cache(maxsize=1)
def _months() -> dict[str, np.ndarray]:
    return data.table("finance")


def _trailing(x: np.ndarray, how: str = "sum") -> np.ndarray:
    """Sum or spread over the last twelve months, nan until there are twelve."""
    windows = np.lib.stride_tricks.sliding_window_view(x, LOOK_BACK, axis=0)
    out = np.full(x.shape, np.nan)
    out[LOOK_BACK - 1 :] = windows.sum(-1) if how == "sum" else windows.std(-1)
    return out


@lru_cache(maxsize=1)
def predictors() -> tuple[np.ndarray, list[str]]:
    """What was known at the end of every month, textbook predictors first.

    The order was fixed before looking at any result: prices of risk, then last month's
    factor returns, then their last twelve months, then the same for every industry.
    """
    table = _months()
    f, y = table["factors"], table["yields"]
    bills = f[:, 6]
    ten, three, baa, aaa = y.T
    industries = table["industries"] - bills[:, None]
    past = _trailing(f[:, :6])
    columns = {
        "term spread": ten - three,
        "default spread": baa - aaa,
        "bill rate against its year": three - _trailing(three) / LOOK_BACK,
        "market, last 12 months": past[:, 0],
        "market volatility, 12 months": _trailing(f[:, 0], "spread"),
        "market, last month": f[:, 0],
    }
    columns |= {f"{name}, last month": f[:, j] for j, name in enumerate(FACTORS) if j}
    columns |= {
        f"{name}, last 12 months": past[:, j] for j, name in enumerate(FACTORS) if j
    }
    names = table["industry_names"]
    columns |= {f"{name}, last month": industries[:, j] for j, name in enumerate(names)}
    slow = _trailing(industries)
    columns |= {f"{name}, last 12 months": slow[:, j] for j, name in enumerate(names)}
    return np.column_stack(list(columns.values())), list(columns)


def horizon(dataset: str) -> int:
    """How many months an outcome of this task covers."""
    return 12 if dataset == "ff-annual" else 1


def _rows(piece: Piece) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Features, outcomes and row months of one task, in time order."""
    table = _months()
    market, total = table["factors"][:, 0], len(table["months"])
    if piece.dataset == "ff-explain":
        # One industry per seed. The other industries are the extra real features.
        order = generator("ff-explain", "industries").permutation(47)
        j = order[piece.seed % 47]
        industries = table["industries"] - table["factors"][:, 6:7]
        others = np.delete(industries, j, axis=1)
        return (
            np.hstack([table["factors"][:, :6], others]),
            industries[:, j],
            np.arange(total),
        )
    x, h = predictors()[0], horizon(piece.dataset)
    ahead = np.lib.stride_tricks.sliding_window_view(market[1:], h).sum(-1)
    rows = np.arange(LOOK_BACK - 1, total - h)
    return x[rows], ahead[rows], rows


def _noise(piece: Piece, base: np.ndarray, size: int) -> np.ndarray:
    """Factors that carry nothing.

    "gaussian": independent draws every month. "orthogonal": the same, with everything the
    base features could explain removed. "walk": slow series that remember 98% of last
    month, like a yield or a valuation ratio.
    """
    rng = generator(piece.dataset, piece.seed, "noise")
    z = rng.standard_normal((len(base), size))
    if piece.kind == "orthogonal":
        frame = np.column_stack([np.ones(len(base)), base])
        z = z - frame @ np.linalg.lstsq(frame, z, rcond=None)[0]
    elif piece.kind == "walk":
        for t in range(1, len(z)):
            z[t] = 0.98 * z[t - 1] + np.sqrt(1 - 0.98**2) * z[t]
    elif piece.kind != "gaussian":
        raise ValueError(f"unknown kind of noise factor: {piece.kind}")
    return z


def _twin(
    x: np.ndarray, y: np.ndarray, rng: np.random.Generator, r2: float = 0.01
) -> tuple[np.ndarray, np.ndarray, float]:
    """Returns redrawn so that the base features explain exactly 1% of the variance.

    One percent a month is about the most that the literature claims for the market
    (Campbell and Thompson 2008). Returns the new outcomes, their means and their spread.
    """
    z = Prepare().fit(x).transform(x)
    lean = glm.least_squares(z, y).predict(z)
    lean = (lean - lean.mean()) / lean.std() * np.sqrt(r2) * y.std()
    mean, sd = y.mean() + lean, float(np.sqrt(1 - r2) * y.std())
    return mean + sd * rng.standard_normal(len(y)), mean, sd


def _true_forecast(
    truth: np.ndarray, gains: np.ndarray, sd: float | None
) -> dict[str, float]:
    """What the true chances, or the true means, score on the redrawn returns.

    The score is taken on the months that the models are scored on, not averaged over what
    might have happened. Luck in 500 months would otherwise put some models ahead of it.
    """
    if sd is None:
        rose = (gains > 0).astype(int)
        return {
            "log_loss": metrics.log_loss(truth, rose),
            "brier": metrics.brier(truth, rose),
        }
    squared = float(np.mean((gains - truth) ** 2))
    return {
        "mse": squared,
        "rmse": float(np.sqrt(squared)),
        "mae": float(np.mean(np.abs(gains - truth))),
        "crps": metrics.crps_gaussian(truth, sd, gains),
        "log_score": metrics.gaussian_log_score(truth, sd, gains),
        "r2": metrics.skill(squared, float(gains.var())),
    }


def make_draw(piece: Piece, first: int = FIRST, step: int = STEP) -> Draw:
    """The rows and the splits of one piece, scored on the months after ``first``."""
    x, y, _ = _rows(piece)
    base, h, n = BASE[piece.dataset], horizon(piece.dataset), len(y)
    direction = piece.dataset == "ff-direction"
    truth = best = None
    if piece.labels == "twin":
        rng = generator(piece.dataset, piece.seed, "twin")
        y, mean, sd = _twin(x[:, :base], y, rng)
        truth = norm.cdf(mean / sd) if direction else mean
        scores = _true_forecast(truth[first:], y[first:], None if direction else sd)

        def best(k: int) -> dict[str, float]:
            return scores if k >= base else {}

    if direction:
        y = (y > 0).astype(int)
    size = 0 if piece.path == "signal" else max(piece.ps)
    split_rng = generator(piece.dataset, piece.seed, "folds")
    everything = {
        "expanding": lambda: walk_forward(n, first, step, h),
        "rolling": lambda: walk_forward(n, first, step, h, window=first - h + 1),
        "purged": lambda: purged_folds(n, 5, h, embargo=LOOK_BACK),
        "shuffled": lambda: folds(y, 5, split_rng, stratify=False),
    }
    return Draw(
        task="binary" if direction else "regression",
        real=(x, None),
        noise=(_noise(piece, x[:, :base], size), None),
        y=(y, None),
        base=base,
        truth=None if truth is None else (truth, None),
        best=best,
        schemes={name: everything[name]() for name in piece.schemes},
        scored=np.arange(first, n),
    )


# ---- a zoo of strategies that know nothing -------------------------------------------------------


def sharpe(returns: np.ndarray) -> float:
    """Mean over spread of monthly excess returns, scaled to a year."""
    return float(np.sqrt(12) * returns.mean() / returns.std())


def _report(
    forecast: np.ndarray, base: np.ndarray, y: np.ndarray, gains: np.ndarray
) -> dict[str, float]:
    """What a proper score, a rank measure and a backtest say about chances of a rise."""
    side = np.where(forecast > base, 1.0, -1.0)
    return {
        "brier_skill": metrics.skill(
            metrics.brier(forecast, y), metrics.brier(base, y)
        ),
        "log_skill": metrics.skill(
            metrics.log_loss(forecast, y), metrics.log_loss(base, y)
        ),
        "auc": metrics.roc_auc(forecast, y),
        "ic": float(np.corrcoef(forecast, gains)[0, 1]),
        # Hold the market when a rise is more likely than not, bills otherwise.
        "sharpe_hold": sharpe(np.where(forecast > 0.5, gains, 0.0)),
        # Bet on the market when a rise is more likely than usual, against it otherwise.
        "sharpe_side": sharpe(side * gains),
    }


def zoo(
    seed: int,
    sizes: tuple[int, ...],
    models: int,
    zoo_size: int = 1000,
    first: int = FIRST,
    step: int = STEP,
) -> list[dict]:
    """Backtest models whose features are pure noise.

    For every size p, ``models`` logistic regressions on p noise factors each forecast the
    direction of the market, refitted walk-forward. Then five factors are picked from a zoo
    of ``zoo_size`` noise factors by their correlation with the outcome: once with the whole
    history in view ("peeking") and once, at every refit, with the past only ("honest").
    """
    x, gains, _ = _rows(Piece("ff-direction", seed, (1,)))
    y, n = (gains > 0).astype(int), len(gains)
    splits = walk_forward(n, first, step)
    rng = generator("ff-zoo", seed)
    base = np.empty(n)
    for split in splits:
        base[split.test] = y[split.train].mean()
    late, out = np.arange(first, n), []

    def backtest(choose: object) -> dict[str, float]:
        forecast = np.empty(n)
        for split in splits:
            z = choose(split)
            ready = Prepare().fit(z[split.train])
            fitted = glm.logistic(ready.transform(z[split.train]), y[split.train])
            forecast[split.test] = fitted.predict(ready.transform(z[split.test]))
        return _report(forecast[late], base[late], y[late], gains[late])

    for p in sizes:
        for _ in range(models):
            z = rng.standard_normal((n, p))
            out.append({"seed": seed, "how": "random", "p": p, **backtest(lambda s: z)})
    for _ in range(models // 10):
        factors = rng.standard_normal((n, zoo_size))

        def strongest(rows: np.ndarray, factors: np.ndarray = factors) -> np.ndarray:
            centred = factors[rows] - factors[rows].mean(axis=0)
            link = centred.T @ (y[rows] - y[rows].mean()) / centred.std(axis=0)
            return np.argsort(-np.abs(link))[:5]

        peek = factors[:, strongest(np.arange(n))]
        out.append({"seed": seed, "how": "peeking", "p": 5, **backtest(lambda s: peek)})
        honest = backtest(lambda s: factors[:, strongest(s.train)])
        out.append({"seed": seed, "how": "honest", "p": 5, **honest})
    market = _report(base[late], base[late], y[late], gains[late])
    market |= {"auc": 0.5, "ic": 0.0, "sharpe_side": float("nan")}
    out.append({"seed": seed, "how": "market", "p": 0, **market})
    return out
