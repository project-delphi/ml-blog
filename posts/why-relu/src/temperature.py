"""Plot the two ReLU features. Run with uv run --no-project --with matplotlib."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

INK, GREY = "#202836", "#555F70"


def draw():
    """Draw both features on identical temperature and output scales."""
    t = np.linspace(16, 24, 81)
    panels = [
        ("Degrees too cold", "20 − T", 20 - t, "#2457A7", 17),
        ("Degrees too warm", "T − 20", t - 20, "#B74316", 23),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(8, 4.2))
    fig.subplots_adjust(left=0.065, right=0.97, top=0.74, bottom=0.21, wspace=0.19)
    for ax, (label, argument, z, colour, example) in zip(axes, panels):
        ax.set_title(label, loc="left", fontsize=15, weight="bold", color=INK, pad=35)
        ax.text(
            0,
            1.07,
            f"ReLU({argument})",
            transform=ax.transAxes,
            fontsize=13,
            color=colour,
        )
        ax.set(xlim=(15.8, 24.2), ylim=(-0.15, 4.15))
        ax.set_xticks(range(16, 25, 2))
        ax.set_yticks(range(5))
        ax.tick_params(length=0, pad=6, colors=GREY, labelsize=11)
        ax.set_xlabel("Room temperature (°C)", color=INK, fontsize=11, labelpad=9)
        ax.spines[:].set_visible(False)
        ax.grid(axis="y", color="#DFE4EB", lw=0.8)
        ax.axvline(20, color="#A1AABA", ls="--", lw=1)
        ax.plot(t, np.maximum(0, z), color=colour, lw=3.5, solid_capstyle="round")
        ax.scatter(example, 3, color=colour, edgecolors="white", s=85, zorder=4)
        ax.text(
            example + (0.4 if example < 20 else -0.4),
            3.12,
            f"{example}°C → 3",
            ha="left" if example < 20 else "right",
            fontsize=11,
            color=colour,
            weight="bold",
        )
    fig.savefig(Path(__file__).with_name("temperature.png"), dpi=300)


if __name__ == "__main__":
    draw()
