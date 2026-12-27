"""Turn the labs' results into the small files that the widgets read.

    python write_widget_data.py      # reads ../data and ../cache, writes ../widgets/data-*.js

The price histories stay out. What goes in is a handful of quoted closes, changes rounded
to a hundredth of a percent without their dates, outcomes (0 or 1), forecasts and scores.
"""

from __future__ import annotations

import json
from itertools import combinations

import numpy as np
import pandas as pd
import torch
from market_lab import (
    CACHE,
    CONTEXT,
    DATA,
    FEATURES,
    LEVELS,
    Reader,
    block_interval,
    daily_loss,
    make_rows,
    read_prices,
    score,
)

WIDGETS = CACHE.parent / "widgets"
STRIKE = 600
PERIODS = {
    "2022-23": ("2022-01-01", "2023-12-31"),
    "2024": ("2024-01-01", "2024-12-31"),
    "2025": ("2025-01-01", "2025-12-31"),
    "2024-25": ("2024-01-01", "2025-12-31"),
}
BLOCKS = [5, 20, 60]


def write(name: str, value: dict) -> None:
    """One file per topic, so that a page loads only what it needs."""
    text = json.dumps(value, separators=(",", ":"))
    path = WIDGETS / f"data-{name}.js"
    path.write_text(
        f"/* Written by python/write_widget_data.py. Do not edit. */\n"
        f"window.RM_DATA = window.RM_DATA || {{}};\nRM_DATA.{name} = {text};\n"
    )
    print(path.name, round(path.stat().st_size / 1000, 1), "kB")


def days(rows: pd.DataFrame, prices: pd.DataFrame) -> dict:
    """The nine sessions of February 2020, and the 64 outcomes known on the 26th."""
    part = rows.loc["2020-02-18":"2020-02-28"]
    known = rows[rows.known <= "2020-02-26"].tail(CONTEXT)
    return {
        "days": [
            {
                "date": d.strftime("%Y-%m-%d"),
                "known": r.known.strftime("%Y-%m-%d"),
                "vix": r.VIXCLS,
                "today": round(r.signed, 3),
                "trailing": round(r.trailing, 3),
                "next": round(100 * (prices.SP500.shift(-1) / prices.SP500 - 1)[d], 3),
            }
            for d, r in part.iterrows()
        ],
        "past64": "".join(str(int(v >= 1)) for v in known.move),
    }


def call_audit() -> dict:
    """Four quoted closes, and 115 pairs of daily changes in per cent."""
    spot = pd.read_csv(DATA / "spy.csv", index_col="date").sort_index()
    call = pd.read_csv(DATA / "call.csv", index_col="date").sort_index()
    both = pd.DataFrame(
        {"spy": spot.close, "call": call.close, "volume": call.option_vol}
    )
    both = both.dropna()
    sessions = spot.loc[both.index[0] : both.index[-1]].index
    if list(both.index) != list(sessions):
        raise ValueError("a session is missing, so 'the next close' would skip a day")
    s, c = both.spy, both.call
    up, gain = s.pct_change().dropna() * 100, c.pct_change().dropna() * 100
    quoted = both.loc["2025-12-10":"2025-12-15"]
    counts = pd.crosstab(np.sign(up), np.sign(gain))
    print("closes", len(both), "| signs\n", counts.to_string())
    print("correlation", round(float(up.corr(gain)), 3))
    below = (c < (s - STRIKE).clip(lower=0)).sum()
    print("closes under what the call was worth at that moment:", int(below))
    return {
        "strike": STRIKE,
        "closes": len(both),
        "below": int(below),
        "quoted": [
            {"date": d, "spy": r.spy, "call": r.call, "volume": int(r.volume)}
            for d, r in quoted.iterrows()
        ],
        # sorted by size, so the order says nothing about the dates
        "changes": [
            [round(a, 2), round(b, 2), int(a > 0), int(b > 0)]
            for a, b in sorted(zip(up, gain))
        ],
    }


def training() -> dict:
    """The miniature's checkpoints against the exact answers."""
    t = json.loads((CACHE / "tiny.json").read_text())
    for point in t["checkpoints"]:
        point["loss"], point["gap"] = round(point["loss"], 4), round(point["gap"], 4)
        point["example"] = [round(v, 4) for v in point["example"]]
    return t


@torch.no_grad()
def frozen_reader(rows: pd.DataFrame) -> dict:
    """The market reader on 10 December 2025 under four rules for the same 64 days."""
    model = Reader()
    model.load_state_dict(torch.load(DATA / "reader7.pt", weights_only=True))
    i = rows.index.get_loc("2025-12-10")
    x = torch.tensor(
        rows[FEATURES].to_numpy()[i - CONTEXT : i + 1], dtype=torch.float32
    )
    move = rows.move.to_numpy()[i - CONTEXT : i]
    out = []
    for level in LEVELS:
        y = torch.tensor(move >= level, dtype=torch.float32)
        query = model.embed(x[None, -1:])
        memory = model.embed(x[None, :-1]) + model.label(y[None, :, None])
        _, weight = model.attn(query, memory, memory, average_attn_weights=False)
        out.append(
            {
                "rule": level,
                "events": int(y.sum()),
                "p": round(model(x[None], y[None]).sigmoid().item(), 4),
                "on_events": [
                    round(v, 3) for v in (weight[0, :, 0] * y).sum(-1).tolist()
                ],
            }
        )
    sizes = {
        k: sum(p.numel() for p in m.parameters()) for k, m in model.named_children()
    }
    return {
        "day": "2025-12-10",
        "rules": out,
        "labels": ["".join(str(int(v >= level)) for v in move) for level in LEVELS],
        "parameters": sizes,
    }


def comparison(rows: pd.DataFrame) -> dict:
    """Every dated forecast, the scores by period, and paired intervals by block length."""
    p = pd.read_csv(
        CACHE / "forecasts.csv", index_col="date", parse_dates=["date", "known"]
    )
    released = pd.read_csv(CACHE / "released.csv", index_col="date", parse_dates=True)
    p = p.join(released, how="inner", validate="one_to_one")
    names = [c for c in p.columns if c not in ("known", "y")]
    table, intervals = {}, {}
    for period, (first, last) in PERIODS.items():
        q = p[p.known.between(first, last)]
        table[period] = {
            "days": len(q),
            "events": int(q.y.sum()),
            "scores": {n: [round(v, 4) for v in score(q.y, q[n])] for n in names},
        }
        loss = {n: daily_loss(q.y.to_numpy(), q[n].to_numpy()) for n in names}
        for a, b in combinations(names, 2):
            intervals[f"{period}|{a}|{b}"] = [
                round(v, 4)
                for block in BLOCKS
                for v in block_interval(loss[a] - loss[b], block)
            ]
    frame = pd.DataFrame({n: s for n, s in table["2024-25"]["scores"].items()}).T
    frame.columns = ["log loss", "Brier", "AUROC"]
    print(frame.sort_values("log loss").to_string())
    (CACHE / "scores.json").write_text(json.dumps(table, indent=1) + "\n")
    return {
        "models": names,
        "dates": [d.strftime("%Y-%m-%d") for d in p.index],
        "known": [d.strftime("%Y-%m-%d") for d in p.known],
        "y": "".join(map(str, p.y)),
        "p": {n: [round(v, 4) for v in p[n]] for n in names},
        "blocks": BLOCKS,
        "table": table,
        "intervals": intervals,
    }


def main() -> None:
    """Write every file. All inputs have to be there (see the README); only causilo.json may wait."""
    prices = read_prices()
    rows = make_rows(prices)
    write("days", days(rows, prices))
    write("call", call_audit())
    write("training", training())
    write("reader", frozen_reader(rows))
    if (CACHE / "causilo.json").exists():
        write("causilo", json.loads((CACHE / "causilo.json").read_text()))
    write("forecasts", comparison(rows))


if __name__ == "__main__":
    main()
