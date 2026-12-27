"""Forecast large moves of the S&P 500 from dated rows, and score every forecast by date.

The question of the series: on the evening of day t, with that day's closes known, how
likely is it that the index closes at least 1% away, up or down, on the next session?

    python market_lab.py            # reads ../data/market.csv, writes ../cache/

`data/market.csv` has the columns date, SP500, VIXCLS for 2017-2025 and is not in the
repository, because the index providers do not allow the histories to be republished.
Without the file the script asks FRED for the same two series. FRED keeps only the last
ten years of SP500, so the download stops working in January 2027.

What is written holds no prices: outcomes (0 or 1), forecasts and scores.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from torch import Tensor, nn

HERE = Path(__file__).resolve().parent
DATA, CACHE = HERE.parent / "data", HERE.parent / "cache"
CONTEXT = 64
FEATURES = ["logvix", "absolute", "trailing", "signed"]
FORMULAS = [
    "vix",
    "logistic",
    "logistic_rate",
]  # their forecasts could be turned back into closes
LEVELS = [0.5, 1.0, 1.5, 2.0]
SEEDS = [7, 11, 19]
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}&cosd=2017-01-01&coed=2025-12-31"
SESSIONS = [251, 251, 252, 253, 252, 251, 250, 252, 250]  # trading days, 2017 to 2025


def read_prices(path: Path = DATA / "market.csv") -> pd.DataFrame:
    """Daily closes of the index and the VIX, checked for gaps, repeats and bad values."""
    if path.exists():
        prices = pd.read_csv(path, index_col=0, na_values=".")
    else:
        parts = [
            pd.read_csv(FRED.format(s), index_col=0, na_values=".")
            for s in ("SP500", "VIXCLS")
        ]
        prices = pd.concat(parts, axis=1)
    prices.index = pd.to_datetime(prices.index)
    prices = prices.sort_index().loc["2017":"2025", ["SP500", "VIXCLS"]]
    prices = prices.dropna(subset=["SP500"])  # the index calendar decides the sessions
    counts = prices.groupby(prices.index.year).size().tolist()
    if not prices.index.is_unique or prices.isna().any().any() or counts != SESSIONS:
        raise ValueError(f"unexpected coverage: {counts}")
    return prices


def make_rows(prices: pd.DataFrame) -> pd.DataFrame:
    """One row per evening: four features, the next move, and the date it is known."""
    r = prices.SP500.pct_change(fill_method=None) * 100
    rows = prices.assign(
        logvix=np.log(prices.VIXCLS / 20),
        absolute=r.abs(),
        trailing=r.abs().rolling(20).mean(),
        signed=r,
        move=r.shift(-1).abs(),
        known=prices.index.to_series().shift(-1),
    )
    return rows.dropna()  # the first 20 sessions and the last one have a blank


class Reader(nn.Module):
    """Two attention heads that read one query from a set of labelled days."""

    def __init__(self) -> None:
        super().__init__()
        self.embed = nn.Linear(4, 16)
        self.label = nn.Linear(1, 16, bias=False)
        self.attn = nn.MultiheadAttention(16, 2, batch_first=True)
        self.head = nn.Sequential(nn.Linear(16, 16), nn.GELU(), nn.Linear(16, 1))

    def forward(self, x: Tensor, labels: Tensor) -> Tensor:
        """One logit per episode. The last row of x is the query and has no label."""
        if labels.shape[1] != x.shape[1] - 1:
            raise ValueError("one label for each day before the query, and none for it")
        query = self.embed(x[:, -1:])
        memory = self.embed(x[:, :-1]) + self.label(labels.unsqueeze(-1))
        read, _ = self.attn(query, memory, memory, need_weights=False)
        return self.head(query + read)[:, 0, 0]


def episodes(rows: pd.DataFrame) -> tuple[Tensor, Tensor, np.ndarray]:
    """Windows of 64 labelled days and one query, with the year the answer was known."""
    if not (rows.known.iloc[:-1].to_numpy() == rows.index[1:].to_numpy()).all():
        raise ValueError("a label must be known on the evening of the next row")
    x = torch.tensor(rows[FEATURES].to_numpy(), dtype=torch.float32)
    z = torch.tensor(rows.move.to_numpy(), dtype=torch.float64)
    width = CONTEXT + 1
    return (
        x.unfold(0, width, 1).transpose(1, 2).contiguous(),
        z.unfold(0, width, 1),
        rows.known.dt.year.to_numpy()[CONTEXT:],
    )


def train(x: Tensor, z: Tensor, years: np.ndarray, seed: int) -> Reader:
    """800 updates on windows whose answer was known by the end of 2021."""
    torch.manual_seed(seed)
    model = Reader()
    optimiser = torch.optim.AdamW(model.parameters(), lr=0.003)
    pool = torch.where(torch.tensor(years <= 2021))[0]
    levels = torch.tensor(LEVELS, dtype=z.dtype)
    for _ in range(800):
        idx = pool[torch.randint(len(pool), (32,))]
        threshold = levels[torch.randint(len(levels), (32, 1))]  # one rule per episode
        y = (z[idx] >= threshold).float()
        logit = model(x[idx], y[:, :-1])
        loss = nn.functional.binary_cross_entropy_with_logits(logit, y[:, -1])
        optimiser.zero_grad()
        loss.backward()
        optimiser.step()
    return model.eval().requires_grad_(False)


def score(y: np.ndarray, p: np.ndarray) -> list[float]:
    """Log loss, Brier score and AUROC."""
    return [float(f(y, p)) for f in (log_loss, brier_score_loss, roc_auc_score)]


def daily_loss(y: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Log loss of each forecast on its own."""
    return -np.log(np.where(y == 1, p, 1 - p))


def block_interval(diff: np.ndarray, block: int, draws: int = 3000) -> list[float]:
    """Middle 95% of the mean when whole runs of `block` sessions are redrawn."""
    rng, n = np.random.default_rng(81), len(diff)
    start = rng.integers(n, size=(draws, (n + block - 1) // block, 1))
    idx = ((start + np.arange(block)) % n).reshape(draws, -1)[:, :n]
    return np.quantile(diff[idx].mean(1), [0.025, 0.975]).tolist()


def baselines(rows: pd.DataFrame, z: Tensor, later: np.ndarray) -> pd.DataFrame:
    """Forecasts of the simple models, all fitted on outcomes known by the end of 2021.

    The three formulas answer in whole percents. With more digits, a forecast gives away the
    closes it was made of, and those are not ours to publish.
    """
    out = pd.DataFrame(index=rows.index[CONTEXT:][later])
    events = (z[:, :-1] >= 1).sum(1).numpy()
    out["rate64"] = (events[later] + 1) / (CONTEXT + 2)
    source = rows[rows.known.dt.year <= 2021]
    target = (source.move >= 1).astype(int)
    now = rows.iloc[CONTEXT:].loc[later]
    models = {
        "vix": (["logvix"], LogisticRegression()),
        "logistic": (FEATURES, LogisticRegression()),
        "trees": (
            FEATURES,
            HistGradientBoostingClassifier(
                max_iter=60, max_leaf_nodes=7, random_state=7
            ),
        ),
    }
    for name, (columns, model) in models.items():
        out[name] = model.fit(source[columns], target).predict_proba(now[columns])[:, 1]
    # the same logistic regression, told how many large moves the last 64 days had
    wide = rows.iloc[CONTEXT:][FEATURES].assign(rate=(events + 1) / (CONTEXT + 2))
    answer = (z[:, -1] >= 1).numpy()
    model = LogisticRegression().fit(wide[~later], answer[~later])
    out["logistic_rate"] = model.predict_proba(wide[later])[:, 1]
    out[FORMULAS] = out[FORMULAS].round(2)
    return out


@torch.no_grad()
def controls(model: Reader, x: Tensor, z: Tensor) -> dict:
    """Ten shuffles that move the labels to other days and keep how many there are."""
    y = (z[:, -1] >= 1).numpy()
    visible = (z[:, :-1] >= 1).float()
    g = torch.Generator().manual_seed(101)
    shuffled = []
    for _ in range(10):
        order = torch.rand(visible.shape, generator=g).argsort(dim=1)
        p = model(x, visible.gather(1, order)).sigmoid().numpy().astype(float)
        shuffled.append(float(log_loss(y, p)))
    return {
        "mean": float(np.mean(shuffled)),
        "min": min(shuffled),
        "max": max(shuffled),
    }


def ambiguous(z: Tensor, years: np.ndarray, rows: pd.DataFrame) -> list[dict]:
    """Training windows whose 64 labels fit two thresholds, and how often the answers differ."""
    source, dates, found = (
        z[years <= 2021],
        rows.index[CONTEXT:][years <= 2021],
        [],
    )
    for low, high in zip(LEVELS, LEVELS[1:]):
        same = ((source[:, :-1] >= low) == (source[:, :-1] >= high)).all(1)
        differ = same & ((source[:, -1] >= low) != (source[:, -1] >= high))
        found.append(
            {
                "low": low,
                "high": high,
                "same_context": int(same.sum()),
                "different_answer": int(differ.sum()),
                "windows": len(source),
                "dates": [str(d.date()) for d in dates[differ.numpy()]],
            }
        )
    return found


def main() -> None:
    """Fit on 2017-2021, forecast 2022-2025, and write the dated results."""
    torch.set_num_threads(1)
    CACHE.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)  # not in the repository, and the reader is saved there
    rows = make_rows(read_prices())
    x, z, years = episodes(rows)
    later = years >= 2022
    result = baselines(rows, z, later)
    result.insert(0, "known", rows.known.iloc[CONTEXT:][later].dt.date)
    result.insert(1, "y", (z[later, -1] >= 1).numpy().astype(int))
    held = years >= 2024
    summary: dict = {
        "sessions": int(sum(SESSIONS)),
        "rows": len(rows),
        "fit_rows": int((rows.known.dt.year <= 2021).sum()),
        "fit_windows": int((years <= 2021).sum()),
        "ambiguous": ambiguous(z, years, rows),
        "parameters": sum(p.numel() for p in Reader().parameters()),
    }
    for seed in SEEDS:
        model = train(x, z, years, seed)
        with torch.no_grad():
            right = (z[later, :-1] >= 1).float()
            result[f"reader{seed}"] = model(x[later], right).sigmoid().numpy()
            if seed == SEEDS[0]:
                wrong = (z[later, :-1] >= 2).float()
                result["wrong_task"] = model(x[later], wrong).sigmoid().numpy()
                summary["shuffled_labels"] = controls(model, x[held], z[held])
                torch.save(model.state_dict(), DATA / "reader7.pt")
    result.to_csv(CACHE / "forecasts.csv", index_label="date", float_format="%.6f")
    (CACHE / "market.json").write_text(json.dumps(summary, indent=1) + "\n")
    known = pd.to_datetime(result.known).dt.year
    print(json.dumps(summary, indent=1))
    for first, last in [(2022, 2023), (2024, 2025)]:
        part = result[known.between(first, last)]
        print(first, last, len(part), "days", part.y.sum(), "events")
        for name in part.columns[2:]:
            print(f"  {name:14s}", np.round(score(part.y, part[name].astype(float)), 4))


if __name__ == "__main__":
    main()
