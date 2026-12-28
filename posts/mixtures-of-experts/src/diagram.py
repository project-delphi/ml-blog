"""Draw the two-expert prediction used in the worked example."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

ink, muted, purple, teal = "#1F2430", "#5F6672", "#4A3AA7", "#1D6E6E"
fig = plt.figure(figsize=(12, 6.3), dpi=180)
ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(630, 0), aspect="equal")
ax.axis("off")


def label(x, y, text, color=ink, size=16, weight="normal"):
    ax.text(
        x, y, text, ha="center", va="center", color=color, fontsize=size, weight=weight
    )


def box(x, y, w, h, color, fill):
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=18",
            lw=1.6,
            ec=color,
            fc=fill,
        )
    )


def arrow(start, end, color=muted, bend=0):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=17,
            lw=1.8,
            color=color,
            shrinkA=0,
            shrinkB=1,
            connectionstyle=f"arc3,rad={bend}",
        )
    )


box(110, 315, 154, 108, ink, "#F4F5F7")
label(110, 294, "Input", weight="bold")
label(110, 338, "$x=0$", size=18)
arrow((187, 315), (310, 315))
box(430, 315, 236, 108, ink, "#F4F5F7")
label(430, 294, "Router", weight="bold")
label(430, 338, "$g(x)$", size=18)
for i, y, value, weight, color, tint, direction in [
    (1, 106, 10, 0.75, purple, "#F2EFFB", -1),
    (2, 524, 20, 0.25, teal, "#E8F5F3", 1),
]:
    arrow((110, 315 + 54 * direction), (310, y), bend=0.31 * direction)
    box(430, y, 236, 124, color, tint)
    label(430, y - 23, f"Expert {i}", color, weight="bold")
    label(430, y + 24, f"$f_{i}(x)={value}$", color, 18)
    arrow((548, y), (707, y), color)
    arrow(
        (548, 315 + 23 * direction),
        (740, y - 33 * direction),
        color,
        bend=-direction * 0.21,
    )
    label(730, 315 + 46 * direction, f"$g_{i}={weight}$", color, 17)
    ax.add_patch(Circle((740, y), 31, fc=tint, ec=color, lw=1.6))
    label(740, y, "×", color, 22, "bold")
    arrow((772, y), (925, 315 + 35 * direction), color, bend=direction * 0.28)
    label(910, y - 22 * direction, f"{value * weight:g}", color, 18, "bold")
ax.add_patch(Circle((925, 315), 33, fc=ink))
label(925, 315, "+", "white", 22, "bold")
arrow((958, 315), (1000, 315), ink)
box(1084, 315, 164, 118, ink, "#F4F5F7")
label(1084, 291, "Output", weight="bold")
label(1084, 338, "12.5", size=22, weight="bold")
fig.savefig(Path(__file__).resolve().parents[1] / "architecture.png")
