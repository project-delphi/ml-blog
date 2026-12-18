"""ELEC2: half-hourly electricity prices, a Market that quotes odds on them, and trees that bet.

**The bet.** Half-hour t comes up UP when its price is above the average of the 48 prices
before it, one day's worth. That is the data set's own label. Both forecasters speak just before
half-hour t begins, so every column built here uses rows before t only, except the time of day
and the day of the week, which the calendar gives away. ``tests/test_elec.py`` scrambles the
future and checks that no column moves.

**The data.** Prices and demand in New South Wales, May 1996 to December 1998 (Harries 1999),
scaled to run from 0 to 1; OpenML data set 151, licence "Public". ``runs/elec_bets.py``
downloads the table and writes what the posts read.

The pipeline libraries (arch, lightgbm) are imported inside the functions that need them, so a
post can import this file without them.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from favgames import kelly as K
from favgames.paths import DATA

TABLE = DATA / "elec2.parquet"
DAY = 48  # half-hours
EPS = 0.01  # added to every price before its log is taken: a few prices are exactly 0
START = 10_000  # the Market's first forecast
FIRST_BET = 18_000  # the trees' first forecast, and the first bet
STEP = 2_000  # both refit every 2,000 half-hours, about six weeks


@dataclass
class Rows:
    """One entry per half-hour that has a full day and two half-hours of history."""

    row: np.ndarray  # its row in the data set
    up: np.ndarray  # 1 if the half-hour came up UP
    half_hour: np.ndarray  # 0 to 47, its place in the day
    move: np.ndarray  # 100 x the change in log price during it
    line: np.ndarray  # the move beyond which it is UP, known beforehand
    market: np.ndarray  # the Market's columns
    trees: pd.DataFrame  # the trees' columns

    def __len__(self):
        return len(self.row)


def lag(a, k=1):
    """The column k rows earlier."""
    return pd.Series(np.asarray(a, float)).shift(k).to_numpy()


def load():
    return pd.read_parquet(TABLE)


def build(df):
    """The bets and the columns that each forecaster may look at."""
    price = df.nswprice.to_numpy(float)
    demand = df.nswdemand.to_numpy(float)
    vic_price = df.vicprice.to_numpy(float)
    vic_demand = df.vicdemand.to_numpy(float)
    transfer = df.transfer.to_numpy(float)
    weekday = df.day.to_numpy(int)
    clock = df.period.to_numpy(float)
    up = (df["class"].to_numpy() == "UP").astype(int)

    log_price = np.log(price + EPS)
    move = 100 * np.r_[np.nan, np.diff(log_price)]
    average = pd.Series(price).shift(1).rolling(DAY).mean().to_numpy()
    line = 100 * (np.log(average + EPS) - lag(log_price))

    # Victoria's columns hold one constant until that market opens; say so to the Market.
    opens = max(
        int(np.argmax(a != a[0])) if (a != a[0]).any() else len(a)
        for a in (vic_price, vic_demand, transfer)
    )
    is_open = (np.arange(len(df)) >= opens).astype(float)

    waves = [f(2 * np.pi * k * clock) for f in (np.sin, np.cos) for k in (1, 2, 3)]
    weekdays = [(weekday == k).astype(float) for k in range(2, 8)]
    known = [
        line,
        lag(demand),
        lag(demand) - lag(demand, DAY + 1),
        lag(demand) - lag(demand, 2),
        lag(is_open),
        lag(is_open) * (lag(vic_price) - lag(price)),
        lag(is_open) * lag(transfer),
    ]
    market = np.column_stack(waves + weekdays + known)

    trees = pd.DataFrame(
        {
            "weekday": weekday,
            "clock": clock,
            "line": line,
            "restless": pd.Series(np.abs(move)).shift(1).rolling(DAY).mean(),
        }
    )
    for k in (1, 2, 3, DAY):
        trees[f"move_{k}"] = lag(move, k)
        trees[f"up_{k}"] = lag(up, k)
        for name, a in (
            ("demand", demand),
            ("vic_price", vic_price),
            ("vic_demand", vic_demand),
            ("transfer", transfer),
        ):
            trees[f"{name}_{k}"] = lag(a, k)

    ok = (
        ~np.isnan(move)
        & ~np.isnan(market).any(1)
        & trees.notna().all(axis=1).to_numpy()
    )
    row = np.flatnonzero(ok)
    assert (np.diff(row) == 1).all()
    market = market[row]
    spread = market[:START].std(0)
    spread[spread < 1e-12] = 1.0  # a column that is constant so far
    return Rows(
        row=row,
        up=up[row],
        half_hour=np.rint(clock[row] * (DAY - 1)).astype(int),
        move=move[row],
        line=line[row],
        market=(market - market[:START].mean(0)) / spread,
        trees=trees.iloc[row].reset_index(drop=True),
    )


def blocks(n, first, step=STEP):
    """Walk forward: learn from the rows before t0, then forecast rows t0 to t1."""
    for t0 in range(first, n, step):
        yield t0, min(n, t0 + step)


def share_above(past, x):
    """The share of past values above x, kept off 0 and 1."""
    past = np.sort(np.asarray(past, float))
    above = len(past) - np.searchsorted(past, x, side="right")
    return (above + 0.5) / (len(past) + 1)


def from_history(d):
    """First half of the Market: how often did this half-hour of the day move that far before?"""
    q = np.full(len(d), np.nan)
    for t0, t1 in blocks(len(d), START):
        for h in range(DAY):
            now = np.arange(t0, t1)[d.half_hour[t0:t1] == h]
            q[now] = share_above(d.move[:t0][d.half_hour[:t0] == h], d.line[now])
    return q


def from_model(d):
    """Second half: forecast the move and the size of its error, then ask the past errors.

    The forecast is linear in the last moves, the calendar and demand; the size of the error
    follows a GARCH(1,1), so it is large after large errors. The chance of UP is the share of
    past errors, each divided by its forecast size, that would carry the price over the line.
    """
    from arch import arch_model

    q = np.full(len(d), np.nan)
    unfinished = 0
    for t0, t1 in blocks(len(d), START):
        past = pd.Series(d.move[:t0] ** 2).groupby(d.half_hour[:t0]).mean()
        size = np.sqrt(past.reindex(range(DAY)).to_numpy())[d.half_hour]
        y, line = d.move / size, d.line / size
        x = d.market[:, d.market[:t0].std(0) > 1e-9]
        how = {
            "mean": "ARX",
            "lags": [1, 2, 3, DAY],
            "vol": "GARCH",
            "p": 1,
            "q": 1,
            "dist": "t",
            "rescale": False,
        }
        fit = arch_model(y[:t0], x=x[:t0], **how).fit(
            disp="off", options={"maxiter": 1000}
        )
        unfinished += int(fit.convergence_flag != 0)
        run = arch_model(y[:t1], x=x[:t1], **how).fix(fit.params)
        centre = y[t0:t1] - run.resid[t0:t1]
        errors = np.asarray(fit.std_resid, float)
        errors = errors[np.isfinite(errors)]
        z = (line[t0:t1] - centre) / run.conditional_volatility[t0:t1]
        q[t0:t1] = share_above(errors, z)
    return q, unfinished


def chance_given(q, up):
    """The chance that a forecast q of UP gave to what happened."""
    return np.where(up == 1, q, 1 - q)


def pool(parts, up):
    """The Market's quote: the mix of its parts that would have earned the most so far.

    Each past bet is an outcome and each part a horse, paid by the chance it gave to what
    happened; the weights are Kelly's split, refitted at every block on past forecasts only.
    """
    parts = np.column_stack(parts)
    q = np.full(len(up), np.nan)
    weights = []
    for t0, t1 in blocks(len(up), FIRST_BET):
        paid = chance_given(parts[START:t0], up[START:t0, None])
        w, _ = K.solve(np.full(len(paid), 1 / len(paid)), paid)
        q[t0:t1] = parts[t0:t1] @ w
        weights.append(w)
    return q, np.array(weights)


def forecast_trees(d, sizes=(100,), first=START, **settings):
    """Boosted trees (LightGBM) that learn from all rows before t0 and forecast the next block.

    Trees are added one after the other, so a model with 1,000 trees contains the one with 100:
    train the largest once and read the forecasts off after each number of trees in ``sizes``.
    Apart from the number of trees, every setting that shapes a model is LightGBM's default, and
    with these the result does not depend on a random seed. (``deterministic`` and
    ``force_col_wise`` only make it independent of the number of threads.)

    Returns the forecasts, and for every size the log-loss on the rows that the trees had
    learned from and how often they were right there, averaged over the models of all blocks.
    """
    import lightgbm as lgb

    sizes = sorted(sizes)
    q = {k: np.full(len(d), np.nan) for k in sizes}
    on_past = {k: [] for k in sizes}
    sign = np.where(d.up == 1, 1, -1)
    for t0, t1 in blocks(len(d), first):
        model = lgb.LGBMClassifier(
            n_estimators=sizes[-1],
            verbose=-1,
            deterministic=True,
            force_col_wise=True,
            **settings,
        )
        model.fit(d.trees.iloc[:t0], d.up[:t0])
        score, done = (
            np.zeros(t1),
            0,
        )  # the sum of the trees so far, for every row up to t1
        for k in sizes:
            score += model.predict(
                d.trees.iloc[:t1],
                raw_score=True,
                start_iteration=done,
                num_iteration=k - done,
            )
            done = k
            q[k][t0:t1] = 1 / (1 + np.exp(-score[t0:]))
            margin = (
                sign[:t0] * score[:t0]
            )  # above 0 if the side it believes in came up
            on_past[k].append((np.logaddexp(0, -margin).mean(), (margin > 0).mean()))
    means = {k: np.mean(v, axis=0) for k, v in on_past.items()}
    return q, {
        k: {"log_loss": float(a), "right": float(b)} for k, (a, b) in means.items()
    }


def recalibrate(q, up, how):
    """Repair forecasts with a curve fitted, before every block, on all past forecasts."""
    from sklearn.isotonic import IsotonicRegression
    from sklearn.linear_model import LogisticRegression

    out = np.full(len(up), np.nan)
    for t0, t1 in blocks(len(up), FIRST_BET):
        past, now = q[START:t0], q[t0:t1]
        if how == "platt":  # a logistic curve through the log-odds
            fit = LogisticRegression(C=1e6).fit(log_odds(past)[:, None], up[START:t0])
            out[t0:t1] = fit.predict_proba(log_odds(now)[:, None])[:, 1]
        elif how == "isotonic":  # any rising staircase, kept off 0 and 1
            fit = IsotonicRegression(out_of_bounds="clip", y_min=1e-3, y_max=1 - 1e-3)
            out[t0:t1] = fit.fit(past, up[START:t0]).predict(now)
        else:
            raise ValueError(how)
    return out


def log_odds(q):
    return np.log(q) - np.log1p(-q)


def log_loss(q, up):
    """Minus the log of the chance given to what happened, one value per bet."""
    return -np.log(chance_given(np.asarray(q, float), up))


def week_interval(x, draws=4000, seed=8, week=7 * DAY, level=0.95):
    """Mean of x and a bootstrap interval for it that redraws whole weeks."""
    weeks = np.asarray(x, float)[: len(x) // week * week].reshape(-1, week).mean(1)
    rng = np.random.default_rng(seed)
    means = weeks[rng.integers(0, len(weeks), (draws, len(weeks)))].mean(1)
    lo, hi = np.quantile(means, [(1 - level) / 2, (1 + level) / 2])
    return float(np.mean(x)), float(lo), float(hi)
