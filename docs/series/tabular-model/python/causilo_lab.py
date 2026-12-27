"""Ask the released Causilo 1.5 the series' question, and watch what happens inside it.

    python causilo_lab.py trace       # one Wednesday, opened up: ../cache/causilo.json
    python causilo_lab.py forecasts   # every date of 2022-2025: ../cache/released.csv
    python causilo_lab.py shuffled    # answers dealt to the wrong rows: ../cache/shuffled.json

`forward` is the whole network in one function, written from section 3 of the report and
the released modules. The script stops if it does not return the package's own answer.

The weights (1.1 GB for each of the two models) are downloaded on first use and are
licensed for research and evaluation, not for commercial use.
"""

from __future__ import annotations

import json
import os
import sys
import time
from importlib.metadata import version

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")

import numpy as np
import pandas as pd
import torch
from market_lab import CACHE, CONTEXT, DATA, FEATURES, Reader, make_rows, read_prices
from torch import Tensor

DAY = "2020-02-26"
NAMES = ["VIX", "today's move", "20-day average move", "today's return"]


def classifier(**options):
    """Causilo's classifier, imported only when a function needs it."""
    from causilo import CausiloClassifier

    return CausiloClassifier(**{"device": "cpu", **options})


def tensors(model, query: np.ndarray) -> tuple[Tensor, Tensor]:
    """The table that the first estimator reads, and its context labels."""
    from causilo.v1_5.data.dataset import join_context

    data = model._engine.state.dataset
    table = join_context(data.training_table(), data.query_table(query, slice(None)))
    first = slice(0, 1)
    return (
        torch.as_tensor(data.signed_views(table, first)),
        torch.as_tensor(data.targets_for(first), dtype=torch.float32),
    )


@torch.no_grad()
def forward(net, table: Tensor, labels: Tensor, *, poke=None, broadcast=True, log=None):
    """Causilo 1.5 from cells to logits. Shapes are for C context rows, Q queries, F columns.

    `poke` adds a small vector to one cell's token, `broadcast=False` cuts the way back
    from the row summaries to the cells, and `log(step, name, cells, cls)` sees each stage.
    """
    from causilo.v1_5.nn.ecdf import fit_ecdf_context

    note = log or (lambda *stage: None)
    c = labels.shape[1]
    columns = table.transpose(1, 2).unsqueeze(-1)  # (1, F, C+Q, 1): a column at a time
    ranks = fit_ecdf_context(columns, c)
    cells = net.feature_embedding(columns, ranks, labels[:, None])  # (1, F, C+Q, 256)
    if poke is not None:
        cells[0, poke[1], poke[0]] += poke[2]
    cls = net.row.latents.expand(1, cells.shape[2], -1, -1)  # (1, C+Q, 4, 256)
    note(0, "encode", cells, cls)
    for i, (column, row) in enumerate(zip(net.columns.layers, net.row.layers), 1):
        cells = column(cells, c)  # context cells -> 256 summaries -> every cell
        note(i, "column", cells, cls)
        by_row = cells.transpose(1, 2)  # (1, C+Q, F, 256): a row at a time
        cls, new = row(cls, by_row)  # block 8 gathers twice and sends nothing back
        if broadcast and i < len(net.row.layers):
            cells = new.transpose(1, 2)
        note(i, "row", cells, cls)
    rows = net.row.pool_latents(cls)  # (1, C+Q, 1024)
    rows = net.prediction.add_context_targets(rows, labels)
    return net.prediction.head(net.prediction(rows, context_rows=c))  # (1, Q, 10)


def window(rows: pd.DataFrame, day: str, n: int) -> tuple[np.ndarray, ...]:
    """The n labelled rows before a day, and that day's features."""
    i = rows.index.get_loc(day)
    x = rows[FEATURES].to_numpy()
    y = (rows.move >= 1).astype(int).to_numpy()
    return x[i - n : i], y[i - n : i], x[i : i + 1]


def shapes(net, table: Tensor, labels: Tensor) -> dict[str, list]:
    """Input and output shapes of the main stages, read from a real pass."""
    seen: dict[str, list] = {}

    def hook(name):
        def save(_module, args, out):
            shape = out[0].shape if isinstance(out, tuple) else out.shape
            seen.setdefault(name, [list(args[0].shape), list(shape)])

        return save

    parts = {
        "projection": net.feature_embedding.projection,
        "column gather": net.columns.layers[0].gather,
        "column broadcast": net.columns.layers[0].broadcast,
        "row gather": net.row.layers[0].gather,
        "row broadcast": net.row.layers[0].broadcast,
        "row output": net.row.output_norm,
        "prediction layer": net.prediction.layers[0],
        "head": net.prediction.head,
    }
    handles = [m.register_forward_hook(hook(k)) for k, m in parts.items()]
    forward(net, table, labels)
    for handle in handles:
        handle.remove()
    return seen


def spread(net, table: Tensor, labels: Tensor, cell: tuple[int, int]) -> dict:
    """Nudge one cell's token and measure how much every other token moves, per stage."""
    size = net.feature_embedding.projection.out_features
    push = torch.randn(size, generator=torch.Generator().manual_seed(5))
    out: dict = {"cell": list(cell)}
    for broadcast in (True, False):
        runs = []
        for poke in (None, (*cell, 0.05 * push)):
            stages: list = []
            logits = forward(
                net,
                table,
                labels,
                poke=poke,
                broadcast=broadcast,
                log=lambda i, name, a, b, s=stages: s.append((i, name, a[0], b[0])),
            )
            runs.append((stages, logits))
        steps = []
        for (i, name, a, s), (_, _, b, t) in zip(runs[0][0], runs[1][0]):
            moved = ((b - a).norm(dim=-1) / a.norm(dim=-1)).T  # (rows, columns)
            slots = ((t - s).norm(dim=-1) / s.norm(dim=-1)).amax(-1)
            steps.append(
                {
                    "block": i,
                    "stage": name,
                    "cells": [[float(f"{v:.2e}") for v in r] for r in moved.tolist()],
                    "cls": [float(f"{v:.2e}") for v in slots.tolist()],
                }
            )
        out["with broadcast" if broadcast else "without broadcast"] = steps
    return out


def symmetries(rows: pd.DataFrame) -> list[dict]:
    """The same six edits to one table, for the small market reader and for Causilo."""
    x, y, q = window(rows, "2025-12-10", CONTEXT)
    order = np.random.default_rng(101).permutation(CONTEXT)
    swap = [1, 0, 2, 3]
    cases = {
        "original": (x, y, q),
        "reverse whole rows": (x[::-1], y[::-1], q),
        "shuffle the labels only": (x, y[order], q),
        "copy the last row": (np.vstack([x, x[-1:]]), np.append(y, y[-1]), q),
        "swap two columns everywhere": (x[:, swap], y, q[:, swap]),
        "swap two columns in the query only": (x, y, q[:, swap]),
    }
    small = Reader()
    small.load_state_dict(torch.load(DATA / "reader7.pt", weights_only=True))
    big = classifier(mode="light")
    out = []
    for name, case in cases.items():
        a, b, c = (np.ascontiguousarray(part) for part in case)
        table = torch.tensor(np.vstack([a, c]), dtype=torch.float32)[None]
        with torch.no_grad():
            p = small(table, torch.tensor(b, dtype=torch.float32)[None]).sigmoid()
        q_big = big.fit(a, b).predict_proba(c)[0, 1]
        out.append({"edit": name, "reader": p.item(), "causilo": float(q_big)})
        print(out[-1], flush=True)
    return out


def quantiles(rows: pd.DataFrame, n: int) -> dict:
    """The regressor's 999 quantiles of the next absolute move, thinned for a chart."""
    from causilo import CausiloRegressor

    i = rows.index.get_loc(DAY)
    x, move = rows[FEATURES].to_numpy(), rows.move.to_numpy()
    model = CausiloRegressor(device="cpu").fit(x[i - n : i], move[i - n : i])
    raw = np.sort(model.predict(x[i : i + 1], output_type="raw")[0])
    levels = np.arange(1, 1000) / 1000
    keep = np.r_[0:999:10, 998]
    return {
        "context": n,
        "levels": levels[keep].round(3).tolist(),
        "values": raw[keep].round(4).tolist(),
        "median": float(raw[499]),
        "q90": float(raw[899]),
        "above_one": float(1 - np.interp(1.0, raw, levels)),
        "move": float(move[i]),
    }


def trace() -> None:
    """Everything the series says about the inside of Causilo 1.5."""
    rows = make_rows(read_prices())
    answers = []
    everything = rows.index.get_loc(DAY)
    for n in (6, 16, 32, 64, 128, 256, 512, everything):
        x, y, q = window(rows, DAY, n)
        p = [
            float(classifier(mode=m).fit(x, y).predict_proba(q)[0, 1])
            for m in ("light", "default")
        ]
        answers.append(
            {"context": n, "events": int(y.sum()), "light": p[0], "default": p[1]}
        )
        print(answers[-1], flush=True)
    x, y, q = window(rows, DAY, 6)
    model = classifier(mode="light").fit(x, y)
    official = model.predict_logits(q)[0]
    net = model._engine.model
    table, labels = tensors(model, q)
    before = float(sum(p.detach().double().sum() for p in net.parameters()))
    logits = forward(net, table, labels)[0, 0, :2]
    drift = float(np.abs(logits.numpy() - official).max())
    if drift > 1e-4:
        raise RuntimeError(f"forward() is {drift} away from the package")
    seen = shapes(net, table, labels)
    # Causilo puts the columns in an order of its own. Match them to ours by their values.
    ours = (x - x.mean(0)) / x.std(0)
    inside = table[0, : len(x)].numpy()
    order = [
        int(np.abs(ours - inside[:, [j]]).max(0).argmin()) for j in range(len(NAMES))
    ]
    if sorted(order) != list(range(len(NAMES))):
        raise RuntimeError(f"cannot tell the columns apart: {order}")
    cell = (5, order.index(3))  # 25 February, the return
    out = {
        "package": version("causilo"),
        "revision": "4ca2275bae85014a19422e8c18fcf8f24c5c14e1",
        "day": DAY,
        "columns": [NAMES[i] for i in order],
        "answers": answers,
        "logits": logits.tolist(),
        "drift": drift,
        "parameters": {
            k: sum(p.numel() for p in m.parameters()) for k, m in net.named_children()
        },
        "shapes": seen,
        "table": table[0].round(decimals=3).tolist(),
        "spread": spread(net, table, labels, cell),
        "symmetries": symmetries(rows),
        "quantiles": [quantiles(rows, n) for n in (64, everything)],
    }
    after = float(sum(p.detach().double().sum() for p in net.parameters()))
    out["weights_unchanged"] = before == after
    (CACHE / "causilo.json").write_text(json.dumps(out, indent=1) + "\n")
    print("drift from the package", drift, "| weights unchanged", before == after)


def forecasts() -> None:
    """Released models on every date whose outcome fell in 2022-2025.

    `*_64` reads the 64 labelled days before each date, as the small reader does.
    `*_all` reads the 1,238 rows that the logistic regressions were fitted on, once.

    Every finished column goes to a partial file in ../data/, and a run that was stopped goes
    on from it. ../cache/released.csv is written at the end and never read.
    """
    from tabicl import TabICLClassifier

    rows = make_rows(read_prices())
    x = rows[FEATURES].to_numpy()
    y = (rows.move >= 1).astype(int).to_numpy()
    year = rows.known.dt.year.to_numpy()
    dates = np.where(year >= 2022)[0]
    source = year <= 2021
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    makers = {
        "causilo_light": lambda: classifier(mode="light", device=device),
        "causilo": lambda: classifier(device=device),
        "tabicl": lambda: TabICLClassifier(device=device, random_state=0),
    }
    partial = DATA / "released-partial.csv"
    out = pd.DataFrame(index=rows.index[dates])
    if partial.exists():
        out = pd.read_csv(partial, index_col=0, parse_dates=True)
        print("going on from", partial.name, "which has", list(out.columns), flush=True)
    for name, make in makers.items():
        model = make()
        if f"{name}_all" not in out:
            fitted = model.fit(x[source], y[source])
            out[f"{name}_all"] = fitted.predict_proba(x[dates])[:, 1]
        if f"{name}_64" not in out:
            start, p = time.time(), []
            for k, i in enumerate(dates):
                past = slice(i - CONTEXT, i)
                p.append(model.fit(x[past], y[past]).predict_proba(x[i : i + 1])[0, 1])
                if k % 200 == 0:
                    print(name, k, round(time.time() - start), "s", flush=True)
            out[f"{name}_64"] = p
        out.to_csv(partial, index_label="date", float_format="%.6f")
    partial.replace(CACHE / "released.csv")
    print(out.describe().round(3).to_string())


def shuffled(draws: int = 3) -> None:
    """Causilo Light on 2024-2025 when the 64 answers are dealt out to the wrong rows."""
    rows = make_rows(read_prices())
    x = rows[FEATURES].to_numpy()
    y = (rows.move >= 1).astype(int).to_numpy()
    dates = np.where(rows.known.dt.year.to_numpy() >= 2024)[0]
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    model = classifier(mode="light", device=device)
    losses = []
    for draw in range(draws + 1):  # draw 0 leaves every answer beside its own row
        rng, p = np.random.default_rng(100 + draw), []
        for i in dates:
            answers = y[i - CONTEXT : i]
            if draw:
                answers = answers[rng.permutation(CONTEXT)]
            fitted = model.fit(x[i - CONTEXT : i], answers)
            p.append(fitted.predict_proba(x[i : i + 1])[0, 1])
        right = np.where(y[dates] == 1, p, 1 - np.array(p))
        losses.append(float(-np.log(right).mean()))
        print("shuffled" if draw else "as they were", losses[-1], flush=True)
    out = {"dates": len(dates), "original": losses[0], "shuffled": losses[1:]}
    (CACHE / "shuffled.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    tasks = {"trace": trace, "forecasts": forecasts, "shuffled": shuffled}
    tasks[sys.argv[1]]()
