"""Boosted trees bet on the price of electricity: everything that Part 8 reads.

    .venv-favorable-games-pipeline/bin/python -m favgames.runs.elec_bets

takes about five minutes and writes

- data/elec2.parquet: the data set (OpenML 151), downloaded once;
- cache/elec-bets.csv.gz: one row per bet, with the Market's chance of UP and the trees';
- cache/elec-bets.json: the summaries that the post quotes;
- widgets/elec-lab.json: the numbers behind the post's lab.

Every forecast is made from earlier rows only (``tests/test_elec.py``).
"""

from __future__ import annotations

import json
import sys
import warnings

import numpy as np
import pandas as pd

from favgames import elec as E
from favgames import kelly as K
from favgames.paths import CACHE, DATA, WIDGETS

SIZES = (10, 20, 30, 50, 70, 100, 150, 200, 300, 500, 700, 1000, 2000, 3000)
SHARES = np.round(np.linspace(0, 1, 21), 2)  # of the Kelly bet
CUTS = (0.0, 0.01, 0.02, 0.05, 0.1)


def fetch():
    from sklearn.datasets import fetch_openml

    df = fetch_openml(
        data_id=151, as_frame=True, data_home=str(DATA / "openml"), parser="auto"
    ).frame
    df["day"] = df["day"].astype(int)
    df["class"] = df["class"].astype(str)
    df.to_parquet(E.TABLE, index=False)


def score(q, market, up):
    """How often a forecast was right, its log-loss, and what it earns against the Market."""
    step = E.log_loss(market, up) - E.log_loss(q, up)
    growth, lo, hi = E.week_interval(step)
    return {
        "right": float(((q > 0.5) == (up == 1)).mean()),
        "log_loss": float(E.log_loss(q, up).mean()),
        "growth": growth,
        "interval": [lo, hi],
        "smallest_chance": float(E.chance_given(q, up).min()),
        "surest": float(
            np.maximum(q, 1 - q).max()
        ),  # the surest it ever was, right or wrong
    }


def reliability(q, market, up, edges):
    """What happened when the forecast for UP lay between two edges."""
    out = []
    for lo, hi in zip(edges[:-1], edges[1:], strict=True):
        m = (q >= lo) & (q < hi)
        step = E.log_loss(market[m], up[m]) - E.log_loss(q[m], up[m])
        out.append(
            {
                "from": float(lo),
                "to": float(hi),
                "bets": int(m.sum()),
                "said": float(q[m].mean()) if m.any() else None,
                "came": float(up[m].mean()) if m.any() else None,
                "market": float(market[m].mean()) if m.any() else None,
                "sum_of_steps": float(step.sum()),
            }
        )
    return out


def with_a_cut(q, market, up, cut):
    """Growth per half-hour if the Market divides its odds by 1 + cut and you may keep cash."""
    o_up, o_down = K.market_odds(market, cut)
    # A side is worth a bet if a dollar on it brings back more than a dollar on average. (With a
    # cut the odds on a nearly sure thing fall below 1, and then no chance makes it worth one.)
    edge_up, edge_down = q * o_up - 1, (1 - q) * o_down - 1
    on_up = np.where(edge_up > 1e-12, edge_up / (o_up - 1), 0)
    on_down = np.where(edge_down > 1e-12, edge_down / (o_down - 1), 0)
    assert not ((on_up > 0) & (on_down > 0)).any()
    assert max(on_up.max(), on_down.max()) < 1
    factor = np.where(
        up == 1,
        1 + on_up * (o_up - 1) - on_down,
        1 + on_down * (o_down - 1) - on_up,
    )
    return {
        "cut": cut,
        "bets": float(((on_up > 0) | (on_down > 0)).mean()),
        "growth": float(np.log(factor).mean()),
    }


def write_lab(lab, market, bets):
    """The lab's numbers. Every week's sum is in hundredths, which is finer than its picture."""
    out = {
        "trees": [int(k) for k in lab],
        "shares": SHARES.tolist(),
        "bets": bets,
        "market": {k: round(market[k], 8) for k in ("right", "log_loss")},
        "growth": [[round(g, 8) for g in v["growth"]] for v in lab.values()],
        "right": [[round(r, 6) for r in v["right"]] for v in lab.values()],
        "weeks": [[[round(s, 2) for s in w] for w in v["weeks"]] for v in lab.values()],
    }
    (WIDGETS / "elec-lab.json").write_text(
        json.dumps(out, separators=(",", ":")) + "\n"
    )


def main():
    warnings.filterwarnings("ignore")
    if not E.TABLE.exists():
        DATA.mkdir(exist_ok=True)
        fetch()
    d = E.build(E.load())
    print(len(d), "half-hours,", len(d) - E.FIRST_BET, "bets", flush=True)
    history = E.from_history(d)
    model, unfinished = E.from_model(d)
    quote, weights = E.pool([model, history], d.up)
    print(
        "the Market is ready; weights",
        weights[0].round(3),
        weights[-1].round(3),
        flush=True,
    )
    trees, on_past = E.forecast_trees(d, SIZES, n_jobs=4)
    print("the trees are ready", flush=True)

    b = slice(E.FIRST_BET, len(d))
    up, market = d.up[b], quote[b]
    bets = pd.DataFrame(
        {
            "half_hour": d.row[b],
            "up": up,
            "market": market,
            "trees_100": trees[100][b],
            "trees_1000": trees[1000][b],
        }
    )
    CACHE.mkdir(exist_ok=True)
    bets.to_csv(
        CACHE / "elec-bets.csv.gz",
        index=False,
        float_format="%.8f",
        compression={"method": "gzip", "mtime": 0},
    )

    weeks = len(up) // (7 * E.DAY)
    whole = weeks * 7 * E.DAY
    lab, sizes, mixes = {}, {}, {}
    for k in SIZES:
        q = trees[k][b]
        sizes[k] = score(q, market, up)
        growth, right, sums = [], [], []
        for share in SHARES:
            mix = K.fractional_equivalent(share, q, market)
            step = E.log_loss(market, up) - E.log_loss(mix, up)
            growth.append(float(step.mean()))
            right.append(float(((mix > 0.5) == (up == 1)).mean()))
            sums.append(step[:whole].reshape(weeks, -1).sum(1).tolist())
        lab[k] = {"growth": growth, "right": right, "weeks": sums}
        # the share that would have earned the most on past bets, refitted before every block
        chosen, w = E.pool([trees[k], np.where(np.isnan(quote), model, quote)], d.up)
        mixes[k] = {**score(chosen[b], market, up), "shares": w[:, 0].round(4).tolist()}
    edges = np.array([0, 0.01, 0.1, 0.3, 0.5, 0.7, 0.9, 0.99, 1 + 1e-9])
    out = {
        "rows": len(d),
        "bets": len(up),
        "weeks": weeks,
        "up_share": float(up.mean()),
        "same_as_before": float((d.up[1:] == d.up[:-1]).mean()),
        "unfinished_fits": unfinished,
        "pool_weights": {
            "model": weights[:, 0].round(4).tolist(),
            "history": weights[:, 1].round(4).tolist(),
        },
        "market": score(market, market, up),
        "model_alone": score(model[b], market, up),
        "history_alone": score(history[b], market, up),
        "trees": sizes,
        "trees_on_past": on_past,
        "chosen_share": mixes,
        "repaired": {
            f"{how} {k}": score(E.recalibrate(trees[k], d.up, how)[b], market, up)
            for how in ("platt", "isotonic")
            for k in (100, 1000)
        },
        "reliability": {
            k: reliability(trees[k][b], market, up, edges) for k in (100, 1000)
        },
        "reliability_market": reliability(market, market, up, edges),
        "cuts": {
            k: [with_a_cut(trees[k][b], market, up, c) for c in CUTS]
            for k in (100, 1000)
        },
        "shares": SHARES.tolist(),
        "share_growth": {k: v["growth"] for k, v in lab.items()},
        "weeks_that_grew": {
            k: int((np.array(v["weeks"][-1]) > 0).sum()) for k, v in lab.items()
        },
    }
    write_lab(lab, out["market"], out["bets"])
    (CACHE / "elec-bets.json").write_text(json.dumps(out, separators=(",", ":")) + "\n")
    for k, s in sizes.items():
        print(
            f"{k:5d} trees: right {s['right']:.4f}  log-loss {s['log_loss']:.4f}  growth {s['growth']:+.4f} [{s['interval'][0]:+.4f}, {s['interval'][1]:+.4f}]  chosen share {mixes[k]['shares'][0]:.2f} to {mixes[k]['shares'][-1]:.2f}: {mixes[k]['growth']:+.4f}"
        )
    print("market", out["market"])


if __name__ == "__main__":
    sys.exit(main())
