"""Numbers and tables the three posts quote, read from ``cache/``.

Every quoted score is the mean over the seeds run, with the seed range beside it:
three seeds are too few for an interval, and too many to report one of them alone.
"""

from __future__ import annotations

import inspect
import json

import numpy as np
from IPython.display import Markdown

from . import plotting as P
from .data import CACHE_DIR

RUNS = P.runs()
NAMES = {m: v[3] for m, v in P.METHODS.items()}


def vals(ds: str, method: str, metric: str = "acc") -> np.ndarray:
    v = RUNS[(RUNS.dataset == ds) & (RUNS.method == method)][metric].to_numpy()
    if len(v) == 0:
        raise KeyError(f"no runs for {ds}/{method}")
    return v


def mean(ds, method, metric="acc") -> float:
    return float(vals(ds, method, metric).mean())


def pct(x: float, d: int = 0) -> str:
    return f"{100 * x:.{d}f}%"


def acc(ds, method) -> str:
    """'79% (78–81%)': mean accuracy over seeds and the seed range."""
    v = vals(ds, method, "acc")
    lo, hi = round(100 * v.min()), round(100 * v.max())
    if lo == hi:
        return f"{100 * v.mean():.0f}%"
    return f"{100 * v.mean():.0f}% ({lo}–{hi}%)"


def num(ds, method, metric) -> str:
    v = vals(ds, method, metric)
    return P.fmt_range(v.mean(), v.min(), v.max())


def n_seeds(ds, method) -> int:
    return len(vals(ds, method))


def table(datasets, methods, metrics=("acc", "nmi", "ari")) -> Markdown:
    head = ["Method"] + [
        f"{P.DATASETS[d]} {m.upper()}" for d in datasets for m in metrics
    ]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for m in methods:
        cells = [NAMES[m]]
        for d in datasets:
            for k in metrics:
                try:
                    cells.append(num(d, m, k))
                except KeyError:
                    cells.append("–")
        lines.append("| " + " | ".join(cells) + " |")
    return Markdown("\n".join(lines))


def source(*fns) -> Markdown:
    """Show the functions that trained the models, as they are in src/deepclust."""
    code = "\n\n".join(inspect.getsource(f).rstrip() for f in fns)
    return Markdown("```python\n" + code + "\n```")


def history(ds, method, seed=0) -> list[dict]:
    return json.loads((CACHE_DIR / "runs" / ds / f"{method}_s{seed}.json").read_text())[
        "history"
    ]


def analysis(name: str) -> dict:
    return json.loads((CACHE_DIR / "analysis" / f"{name}.json").read_text())


def per_seed(ds, method, metric="acc", pct_: bool = True) -> str:
    """'79%, 80% and 78%' -- every seed's value, in seed order."""
    v = (
        RUNS[(RUNS.dataset == ds) & (RUNS.method == method)]
        .sort_values("seed")[metric]
        .to_numpy()
    )
    s = [pct(x) if pct_ else f"{x:.2f}" for x in v]
    return s[0] if len(s) == 1 else ", ".join(s[:-1]) + " and " + s[-1]


def spread(ds, method, metric="acc") -> float:
    v = vals(ds, method, metric)
    return float(v.max() - v.min())


def seed_val(ds, method, seed, metric="acc") -> float:
    r = RUNS[(RUNS.dataset == ds) & (RUNS.method == method) & (RUNS.seed == seed)]
    return float(r[metric].iloc[0])
