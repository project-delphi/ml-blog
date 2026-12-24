"""The cover of the landing page: one coin, a hundred gamblers, three stakes.

These are the gamblers of the landing page's own lab (``widgets/coinlab.js``), drawn at
the three stakes that the page tells the reader to try. The coins come from the lab's
random number generator with the lab's seed, so the picture and the lab show the same
hundred games.

    MPLBACKEND=Agg .venv-favorable-games/bin/python -m favgames.runs.series_cover
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from favgames import plot as fp

GAMBLERS, TOSSES, SEED = 100, 500, 1961
HERE = Path(__file__).resolve().parents[3]


def mulberry32(seed: int):
    """The lab's generator (``mulberry32`` in ``widgets/favkit.js``), number for number."""
    mask = 0xFFFFFFFF
    a = seed & mask

    def draw() -> float:
        nonlocal a
        a = (a + 0x6D2B79F5) & mask
        t = ((a ^ (a >> 15)) * (1 | a)) & mask
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & mask)) & mask) ^ t
        return ((t ^ (t >> 14)) & mask) / 4294967296

    return draw


def heads(p: float) -> np.ndarray:
    """One row per gambler, one column per toss: 1 for a head."""
    rows = []
    for k in range(GAMBLERS):
        draw = mulberry32(SEED + 7919 * k)
        rows.append([draw() < p for _ in range(TOSSES)])
    return np.array(rows, dtype=int)


def paths(tosses: np.ndarray, f: float) -> tuple[np.ndarray, int]:
    """The fortunes as powers of ten, and the row of the gambler in the middle."""
    steps = np.where(tosses == 1, np.log10(1 + f), np.log10(1 - f))
    fortunes = np.hstack([np.zeros((GAMBLERS, 1)), steps.cumsum(axis=1)])
    order = np.argsort(tosses.sum(axis=1), kind="stable")
    return fortunes, int(order[(GAMBLERS - 1) // 2])


def main() -> None:
    fp.setup()
    tosses = heads(0.6)
    panels = [
        (0.20, "Stake 20%"),
        (0.39, "Stake 39%"),
        (0.60, "Stake 60%"),
    ]
    fig, axes = plt.subplots(1, 3, sharey=True, figsize=(1200 / 140, 630 / 140))
    x = np.arange(TOSSES + 1)
    for ax, (f, name) in zip(axes, panels):
        fortunes, middle = paths(tosses, f)
        for row in fortunes:
            ax.plot(x, row, color=fp.PURPLE, lw=0.6, alpha=0.28)
        ax.plot(x, fortunes[middle], color=fp.TEAL, lw=2.4)
        ax.axhline(0, color=fp.INK, lw=1, ls="--")
        ax.set_title(name, fontsize=13)
        ax.set_xlim(0, TOSSES)
        ax.set_ylim(-12, 12)
        ax.set_xticks([0, 250, 500])
        print(
            f"{name}: the middle ends at {10 ** fortunes[middle, -1]:.3g} times the start, "
            f"{(fortunes[:, -1] < -1e-12).sum()} of {GAMBLERS} end below it"
        )
    ticks = [-10, -5, 0, 5, 10]
    axes[0].set_yticks(ticks, ["$10^{-10}$", "$10^{-5}$", "1", "$10^{5}$", "$10^{10}$"])
    axes[0].set_ylabel("money, in multiples of the start", fontsize=11)
    axes[1].set_xlabel("tosses", fontsize=11)
    fig.suptitle(
        "One coin that lands heads 60% of the time, a hundred gamblers",
        fontsize=14,
        fontweight="bold",
    )
    fig.tight_layout()
    fp.save_cover(fig, HERE)


if __name__ == "__main__":
    main()
