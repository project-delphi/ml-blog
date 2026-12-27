"""Test the labs, and write the numbers that the widgets' JavaScript must reproduce.

    .venv-tabular-fm/bin/python series/tabular-model/checks/check_labs.py

The dates are tested on invented prices, so the script runs without `data/`. The invented
prices never reach a post. `expected.json` is read by check_model.mjs.
"""

from __future__ import annotations

import json
import math
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import (
    brier_score_loss,
    log_loss,
    mean_pinball_loss,
    roc_auc_score,
)

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "python"))

import market_lab as market  # noqa: E402
import scm_lab as scm  # noqa: E402

done: list[str] = []


def ok(what: str, passed: object) -> None:
    """Stop at the first test that fails."""
    if not passed:
        raise SystemExit(f"FAIL {what}")
    done.append(what)


def invented_prices() -> pd.DataFrame:
    """A random walk with the calendar of nobody's market."""
    rng = np.random.default_rng(4)
    dates = pd.bdate_range("2021-01-04", periods=400)
    walk = 100 * np.exp(np.cumsum(rng.normal(0, 0.012, 400)))
    vix = 18 + 6 * np.abs(rng.normal(size=400))
    return pd.DataFrame({"SP500": walk, "VIXCLS": vix}, index=dates)


def recipe() -> dict:
    """The coin that copies or flips: Parts 3 to 5 and 7."""
    ok(
        "XOR on all four inputs",
        [h ^ b for h, b in product((0, 1), repeat=2)] == [0, 1, 1, 0],
    )
    ok("the traced row (H, E, X, Y)", tuple(scm.generate(1, 0, 0)) == (1, 0, 1, 1))
    ok(
        "forcing X leaves H and Y alone",
        tuple(scm.generate(1, 0, 0, set_x=0)) == (1, 0, 0, 1),
    )
    data = scm.Inputs(((0, 0), (1, 1)), 1)
    ok("two matches give 70%", math.isclose(scm.bayes(data)[1], 0.7))
    ok(
        "the first update moves w from 0 to 0.1",
        math.isclose(scm.update(data, 1, 0.0, 0.1), 0.1),
    )
    eps, w = 1e-6, 0.3
    slope = [scm.loss(scm.predict(data, w + s), 1) for s in (eps, -eps)]
    ok(
        "(q - y)s is the slope of the loss",
        math.isclose(
            (slope[0] - slope[1]) / (2 * eps),
            (scm.predict(data, w) - 1) * 2,
            abs_tol=1e-7,
        ),
    )
    worlds = scm.enumerate_predictions()
    ok("32 visible inputs", len(worlds) == 32)
    ok(
        "Bayes' rule equals the count over 128 worlds",
        all(math.isclose(p, scm.bayes(d)[1]) for d, p in worlds.items()),
    )
    ok("no context, no opinion", scm.bayes(scm.Inputs((), 1))[1] == 0.5)
    return {
        "exact": [[list(map(list, d.context)), d.x_star, p] for d, p in worlds.items()],
        "updates": [
            [list(map(list, d.context)), d.x_star, y, w0, scm.update(d, y, w0, 0.1)]
            for d in worlds
            for y, w0 in ((0, 0.0), (1, 0.4))
        ],
        "vector": [
            [
                u,
                v,
                draw,
                direct,
                *(
                    scm.vector_row(u, v, draw, direct)[k]
                    for k in ("h2", "x1", "prob_b", "x2", "y")
                ),
            ]
            for u, v, draw, direct in product(
                (-1, 0, 1), (0, 1), (0.2, 0.6, 0.8), (True, False)
            )
        ],
    }


def dates() -> None:
    """No row may know its own answer, or anything else that comes later."""
    prices = invented_prices()
    rows = market.make_rows(prices)
    ok(
        "dates are sorted and unique",
        rows.index.is_monotonic_increasing and rows.index.is_unique,
    )
    ok("every answer is known after its evening", (rows.known > rows.index).all())
    cut = rows.index[200]
    past = market.make_rows(prices.loc[:cut])
    ok(
        "features do not change when the future is cut off",
        np.array_equal(past[market.FEATURES], rows.loc[past.index, market.FEATURES]),
    )
    wild = prices.copy()
    wild.loc[wild.index > cut, "SP500"] *= 3
    ok(
        "or when it is made up",
        np.array_equal(
            market.make_rows(wild).loc[:cut, market.FEATURES],
            rows.loc[:cut, market.FEATURES],
        ),
    )
    x, z, _ = market.episodes(rows)
    ok("64 labelled days and one question", x.shape[1:] == (65, 4) and z.shape[1] == 65)
    query = rows.index[market.CONTEXT :]
    ok(
        "the last label shown is known on the evening of the question",
        (rows.known.iloc[market.CONTEXT - 1 : -1].to_numpy() == query.to_numpy()).all(),
    )
    swapped = rows.assign(known=rows.known.shift(-1).ffill())
    try:
        market.episodes(swapped)
    except ValueError:
        ok("a label that comes a day late is refused", True)
    else:
        ok("a label that comes a day late is refused", False)

    torch.manual_seed(0)
    model = market.Reader().eval()
    y = (z >= 1).float()
    base = model(x[:8], y[:8, :-1])
    try:
        model(x[:8], y[:8])  # 65 answers, the hidden one among them
    except ValueError:
        ok("a window that brings its own answer is refused", True)
    else:
        ok("a window that brings its own answer is refused", False)
    shown = [rows.move.iloc[i : i + market.CONTEXT].to_numpy() for i in range(8)]
    ok(
        "the answers shown are those of the 64 days before",
        np.array_equal(z[:8, :-1].numpy(), np.stack(shown)),
    )
    order = torch.randperm(64)
    mixed = torch.cat([x[:8, :-1][:, order], x[:8, -1:]], 1)
    ok(
        "the order of the labelled days does not matter",
        torch.allclose(base, model(mixed, y[:8, :-1][:, order]), atol=1e-5),
    )
    ok(
        "their answers do",
        not torch.allclose(base, model(x[:8], y[:8, :-1][:, order]), atol=1e-4),
    )


def recovered(chance: np.ndarray, closes: np.ndarray) -> float:
    """The share of closes that a straight line in the log odds gives back to the cent."""
    odds = np.log(chance / (1 - chance))
    slope, start = np.polyfit(odds, np.log(closes), 1)
    return float((np.abs(np.exp(start + slope * odds) - closes) < 0.005).mean())


def results() -> None:
    """The files of forecasts, as they are published."""
    cache = HERE.parent / "cache"
    p = pd.read_csv(cache / "forecasts.csv", parse_dates=["date", "known"])
    q = pd.read_csv(cache / "released.csv", parse_dates=["date"])
    ok(
        "one forecast per date",
        p.date.is_unique and p.date.is_monotonic_increasing and q.date.is_unique,
    )
    ok("scored after they were made", (p.known > p.date).all())
    chances = [c for c in p.columns if c not in ("date", "known", "y")]
    ok(
        "every chance is a chance",
        p[chances].gt(0).all().all() and p[chances].lt(1).all().all(),
    )
    ok(
        "no prices are published",
        not {"SP500", "VIXCLS", *market.FEATURES} & {*p.columns, *q.columns},
    )
    whole = 100 * p[market.FORMULAS]
    ok(
        "the formulas answer in whole percents",
        (whole - whole.round()).abs().lt(1e-9).all().all(),
    )
    if (market.DATA / "market.csv").exists():
        closes = market.read_prices().VIXCLS.reindex(p.date).to_numpy()
        ok(
            "no forecast gives the closes of the VIX back",
            all(
                recovered(f[c].to_numpy(), closes) < 0.1
                for f in (p, q)
                for c in f
                if c in {*chances, *q.columns[1:]}
            ),
        )
    held = p[p.known.dt.year.between(2024, 2025)]
    ok("502 dates in the held-out years", len(held) == 502)


def scores() -> dict:
    """Scores, votes and intervals by other people's code."""
    from scipy.stats import beta

    rng = np.random.default_rng(2)
    y = rng.integers(0, 2, 60)
    q = np.round(rng.uniform(0.05, 0.95, 60), 1)  # one decimal, so there are ties
    q = q.clip(0.1, 0.9)
    move, guess = rng.normal(size=40), 0.3
    s = torch.tensor([800.0, 799.0, -5.0, 799.0], dtype=torch.float64)
    keys, values = rng.normal(size=(5, 3)), rng.normal(size=(5, 2))
    ask = rng.normal(size=3)
    out = torch.nn.functional.scaled_dot_product_attention(
        *(torch.tensor(a)[None] for a in (ask[None], keys, values))
    )
    return {
        "y": y.tolist(),
        "q": q.tolist(),
        "auroc": float(roc_auc_score(y, q)),
        "brier": float(brier_score_loss(y, q)),
        "logloss": float(log_loss(y, q)),
        "move": move.tolist(),
        "guess": guess,
        "pinball": {
            t: float(mean_pinball_loss(move, np.full(40, guess), alpha=t))
            for t in (0.1, 0.5, 0.9)
        },
        "softmax_in": s.tolist(),
        "softmax": s.softmax(0).tolist(),
        "attend": {
            "q": ask.tolist(),
            "k": keys.tolist(),
            "v": values.tolist(),
            "out": out[0, 0].tolist(),
        },
        "beta": [
            [a, b, *beta.ppf([0.05, 0.95], a, b).tolist()]
            for a, b in ((4, 4), (7, 3), (31, 35))
        ],
    }


def main() -> None:
    """Run every test, then write expected.json."""
    expected = {"recipe": recipe()}
    dates()
    results()
    expected["scores"] = scores()
    table = json.loads((HERE.parent / "cache" / "scores.json").read_text())
    expected["table"] = table
    (HERE / "expected.json").write_text(json.dumps(expected) + "\n")
    print("\n".join(f"ok   {d}" for d in done))
    print(f"ALL {len(done)} LAB TESTS PASS")


if __name__ == "__main__":
    main()
