"""Train a miniature of Causilo's design on invented tables whose exact answer is known.

    python tiny_lab.py        # about four minutes on one CPU core; writes ../cache/tiny.json

Each table has six labelled rows and two questions, made by the vector recipe of Part 5
(`scm_lab.vector_row`). A coin decides, once per table, whether the recipe has the direct
arrow from h0 to h2. Nobody tells the reader. Because the recipe is so small, the exact
probability of every answer can be worked out by counting, and the network can be compared
with it. The network never sees an exact answer: it only sees outcomes.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from itertools import product
from pathlib import Path

import torch
from scm_lab import vector_row
from torch import Tensor, nn
from torch.nn import functional as fn

CACHE = Path(__file__).resolve().parent.parent / "cache"
C, Q, D = 6, 2, 16  # context rows, query rows, numbers per token
STEPS, BATCH, SEED = 12_800, 64, 314
CHECKPOINTS = [0, 10, 100, 400, 1600, 6400, 12_800]
Key = tuple[float, int, int]

# A table for the page. Rows at x1 = 0.5 or -0.5 are the only ones that can tell the two
# recipes apart, and three of the six are such rows.
EXAMPLE = [
    [0.5, 1, 1],
    [-0.5, 0, 0],
    [1.0, 1, 1],
    [-1.5, 0, 0],
    [0.5, 0, 1],
    [0.0, 1, 0],
]
QUESTIONS = [[0.5, 0], [-0.5, 1]]


def joint(direct: bool) -> dict[Key, float]:
    """Probability of each visible row (x1, blue, y) under one recipe, by counting."""
    cells: dict[Key, float] = defaultdict(float)
    for u, v in product((-1, 0, 1), repeat=2):
        row = vector_row(u, v, 0.0, direct)
        for blue in (0, 1):
            chance = row["prob_b"] if blue else 1 - row["prob_b"]
            cells[row["x1"], blue, row["y"]] += chance / 9
    return dict(cells)


JOINT = [joint(False), joint(True)]


def exact(context: list[list[float]], query: list[float]) -> float | None:
    """P(y = 1) for one query, or None when neither recipe can make the context."""
    weight = [math.prod(p.get(tuple(r), 0.0) for r in context) for p in JOINT]
    mass = [
        sum(w * p.get((*query, y), 0.0) for w, p in zip(weight, JOINT)) for y in (0, 1)
    ]
    return mass[1] / sum(mass) if sum(mass) else None


def batch(g: torch.Generator, n: int, c: int = C) -> tuple[Tensor, Tensor, Tensor]:
    """Make n fresh tables: one coin for the recipe per table, new draws for every row."""
    direct = torch.randint(2, (n, 1), generator=g).bool()
    u, v = torch.randint(-1, 2, (2, n, c + Q), generator=g).unbind(0)
    a = 2 * u + v
    blue = torch.rand((n, c + Q), generator=g) < 0.5 + 0.2 * (u - v)
    y = torch.where(direct, a - 3 * v + u, a) > 0
    x = torch.stack([a / 2, blue.float()], dim=-1)
    return x, y[:, :c].float(), y[:, c:].float()


def answers(x: Tensor, yc: Tensor) -> Tensor:
    """The exact probability for every query of a batch."""
    c = yc.shape[1]
    out = [
        [exact([[*r, y] for r, y in zip(t[:c], ys)], q) for q in t[c:]]
        for t, ys in zip(x.tolist(), yc.tolist())
    ]
    return torch.tensor(out, dtype=torch.float64)


class Read(nn.Module):
    """One attention step with two heads: `ask` reads `memory` and adds what it finds."""

    def __init__(self) -> None:
        super().__init__()
        self.mha = nn.MultiheadAttention(D, 2, batch_first=True)
        self.norm = nn.LayerNorm(D)

    def forward(self, ask: Tensor, memory: Tensor) -> Tensor:
        """Every token in `ask` can read only `memory`."""
        return self.norm(ask + self.mha(ask, memory, memory, need_weights=False)[0])


class Block(nn.Module):
    """A column update through two summaries, then a row update through two CLS tokens."""

    def __init__(self, last: bool) -> None:
        super().__init__()
        self.induce = nn.Parameter(torch.randn(1, 2, D) * 0.15)
        self.inward, self.outward, self.gather, self.second = [Read() for _ in range(4)]
        self.last = last

    def forward(self, cells: Tensor, cls: Tensor, c: int) -> tuple[Tensor, Tensor]:
        """Refine the cells and the CLS tokens. The last block only fills the CLS tokens."""
        b, n, f, d = cells.shape
        column = cells.transpose(1, 2).reshape(b * f, n, d)
        summary = self.inward(self.induce.expand(b * f, -1, -1), column[:, :c])
        column = self.outward(column, summary)
        row = column.reshape(b, f, n, d).transpose(1, 2).reshape(b * n, f, d)
        if self.last:
            cls = self.second(self.gather(cls, row), row)
        else:
            cls = self.gather(cls, torch.cat((cls, row), 1))
            both = self.second(torch.cat((cls, row), 1), cls)
            cls, row = both[:, :2], both[:, 2:]
        return row.reshape(b, n, f, d), cls


class Miniature(nn.Module):
    """Two blocks and one reading layer. No recipe, hidden state or query answer goes in."""

    def __init__(self) -> None:
        super().__init__()
        self.value = nn.Sequential(nn.Linear(2, D), nn.GELU(), nn.Linear(D, D))
        self.target = nn.Linear(1, D)
        self.cls = nn.Parameter(torch.randn(1, 2, D) * 0.15)
        self.first, self.last = Block(False), Block(True)
        self.row_target = nn.Linear(1, 2 * D)
        self.row_read = nn.MultiheadAttention(2 * D, 2, batch_first=True)
        self.head = nn.Sequential(
            nn.LayerNorm(2 * D), nn.Linear(2 * D, D), nn.GELU(), nn.Linear(D, 1)
        )

    def forward(self, x: Tensor, yc: Tensor) -> Tensor:
        """Logits for the query rows. Each cell carries its value and its column's type."""
        b, n, _ = x.shape
        c = yc.shape[1]
        kinds = torch.tensor([0.0, 1.0]).expand_as(x)  # numerical or categorical column
        cells = self.value(torch.stack((x, kinds), -1))
        labelled = cells[:, :c] + self.target(yc[..., None])[:, :, None]
        cells = torch.cat((labelled, cells[:, c:]), 1)
        cls = self.cls.expand(b * n, -1, -1)
        cells, cls = self.first(cells, cls, c)
        _, cls = self.last(cells, cls, c)
        rows = cls.reshape(b, n, 2 * D)
        memory = rows[:, :c] + self.row_target(yc[..., None])
        query = rows[:, c:]
        read = self.row_read(query, memory, memory, need_weights=False)[0]
        return self.head(query + read).squeeze(-1)


def fingerprint(model: nn.Module) -> str:
    """A short hash of every weight, to show that a frozen model stays frozen."""
    joined = b"".join(p.detach().numpy().tobytes() for p in model.parameters())
    return hashlib.sha256(joined).hexdigest()[:12]


def every_labelling(model: nn.Module) -> list[dict]:
    """The page's table under all 64 ways to label its six rows, with the weights fixed."""
    x = torch.tensor([r[:2] for r in EXAMPLE] + QUESTIONS, dtype=torch.float32)
    out = []
    for labels in product((0, 1), repeat=C):
        yc = torch.tensor([labels], dtype=torch.float32)
        with torch.no_grad():
            p = model(x[None], yc).sigmoid()[0].tolist()
        rows = [[r[0], r[1], y] for r, y in zip(EXAMPLE, labels)]
        truth = [exact(rows, q) for q in QUESTIONS]
        out.append(
            {
                "y": "".join(map(str, labels)),
                "model": [round(v, 5) for v in p],
                "exact": [None if v is None else round(v, 5) for v in truth],
            }
        )
    return out


def other_lengths(model: nn.Module) -> list[dict]:
    """How far the frozen model is from the exact answer on tables of other lengths."""
    out = []
    for c in (1, 2, 4, 6, 8, 12, 24):
        x, yc, hidden = batch(torch.Generator().manual_seed(SEED + 3), 2000, c)
        best = answers(x, yc)
        with torch.no_grad():
            z = model(x, yc).double()
        likely = torch.where(hidden.bool(), best, 1 - best)
        out.append(
            {
                "rows": c,
                "gap": round((z.sigmoid() - best).abs().mean().item(), 4),
                "loss": round(
                    fn.binary_cross_entropy_with_logits(z, hidden.double()).item(), 4
                ),
                "exact_loss": round(-likely.log().mean().item(), 4),
            }
        )
        print(out[-1])
    return out


def strange_rule(model: nn.Module) -> list[dict]:
    """A rule outside the practice world: the answer is 1 exactly when the colour is blue."""
    out = []
    for c in (6, 24):
        x, _, _ = batch(torch.Generator().manual_seed(SEED + 4), 2000, c)
        blue = x[..., 1]
        with torch.no_grad():
            p = model(x, blue[:, :c]).sigmoid()
        right = ((p > 0.5) == (blue[:, c:] > 0.5)).float().mean().item()
        out.append({"rows": c, "right": round(right, 3)})
        print("colour rule", out[-1])
    return out


def main() -> None:
    """Train on fresh tables and compare with the exact answers along the way."""
    torch.set_num_threads(1)
    torch.manual_seed(SEED)
    train_g = torch.Generator().manual_seed(SEED + 1)
    x, yc, hidden = batch(torch.Generator().manual_seed(SEED + 2), 256)
    best = answers(x, yc)
    model = Miniature()
    optimiser = torch.optim.AdamW(model.parameters(), lr=0.002)
    schedule = torch.optim.lr_scheduler.LambdaLR(
        optimiser, lambda i: 0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * i / STEPS))
    )
    example = torch.tensor([r[:2] for r in EXAMPLE] + QUESTIONS)[None].float()
    example_y = torch.tensor([[r[2] for r in EXAMPLE]]).float()
    points = []
    for step in range(STEPS + 1):
        if step in CHECKPOINTS:
            with torch.no_grad():
                z = model(x, yc)
                p = z.sigmoid()
                points.append(
                    {
                        "step": step,
                        "tables": step * BATCH,
                        "loss": fn.binary_cross_entropy_with_logits(z, hidden).item(),
                        "gap": (p - best).abs().mean().item(),
                        "p": [round(v, 3) for v in p.flatten().tolist()],
                        "example": model(example, example_y).sigmoid()[0].tolist(),
                    }
                )
            print({k: v for k, v in points[-1].items() if k != "p"}, flush=True)
        if step == STEPS:
            break
        features, visible, wanted = batch(train_g, BATCH)
        loss = fn.binary_cross_entropy_with_logits(model(features, visible), wanted)
        optimiser.zero_grad()
        loss.backward()
        optimiser.step()
        schedule.step()
    before = fingerprint(model)
    labellings = every_labelling(model)
    likely = torch.where(hidden.bool(), best, 1 - best)
    out = {
        "parameters": sum(p.numel() for p in model.parameters()),
        "exact": [round(v, 3) for v in best.flatten().tolist()],
        "outcome": hidden.flatten().int().tolist(),
        "exact_loss": -likely.log().mean().item(),
        "checkpoints": points,
        "example": EXAMPLE,
        "questions": QUESTIONS,
        "example_exact": [exact(EXAMPLE, q) for q in QUESTIONS],
        "labellings": labellings,
        "lengths": other_lengths(model),
        "strange": strange_rule(model),
        "fingerprint": [before, fingerprint(model)],
    }
    CACHE.mkdir(exist_ok=True)
    (CACHE / "tiny.json").write_text(json.dumps(out) + "\n")
    print("exact loss", out["exact_loss"], "exact example", out["example_exact"])
    print("weights", out["fingerprint"], "parameters", out["parameters"])


if __name__ == "__main__":
    main()
