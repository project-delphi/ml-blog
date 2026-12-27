"""Draw cover.png for each of the twelve posts, 1200 x 630, from the series' own numbers.

    .venv-tabular-fm/bin/python series/tabular-model/checks/make_covers.py [part ...]

Each cover is the picture of its post's main claim. Look at a cover after redrawing it.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

SERIES = Path(__file__).resolve().parents[1]
POSTS = SERIES.parents[1] / "posts"
SLUGS = re.findall(r"slug: (\S+)", (SERIES / "parts.yml").read_text())
PURPLE, AMBER, MAGENTA, GREEN = "#4A3AA7", "#9A5B00", "#A8437A", "#009E73"
BLUE, INK, MUTED, RULE = "#0072B2", "#1B1E27", "#5A6070", "#DFE2E8"
STYLE = {
    "font.size": 19,
    "axes.edgecolor": RULE,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.spines.top": False,
    "axes.spines.right": False,
}


def data(name: str) -> dict:
    """What the widgets of a topic read."""
    text = (SERIES / "widgets" / f"data-{name}.js").read_text()
    return json.loads(
        text[text.index(f"RM_DATA.{name} = ") :].split(" = ", 1)[1].rstrip(";\n")
    )


def canvas(title: str, bare: bool = False):
    """A page with a title, and axes that can be switched off."""
    fig, ax = plt.subplots(figsize=(12, 6.3))
    fig.suptitle(title, fontsize=27, fontweight="bold", color=INK, y=0.955)
    fig.subplots_adjust(left=0.095, right=0.955, top=0.855, bottom=0.14)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)
    if bare:
        ax.set_axis_off()
        ax.set_position([0.02, 0.02, 0.96, 0.84])
        ax.set(xlim=(0, 12), ylim=(0, 5.3))
    else:
        ax.grid(axis="y", color=RULE)
    return fig, ax


def say(ax, x, y, text, colour=INK, size=22, **more):
    """Bold words on the picture, centred unless told otherwise."""
    more = {"ha": "center", "va": "center", "fontweight": "bold", **more}
    ax.text(x, y, text, color=colour, fontsize=size, **more)


def box(ax, x, y, w, h, text, colour, fill=0.14, size=21, **more):
    """A rounded box around (x, y) with words in it."""
    style = "round,pad=0,rounding_size=0.12"
    kind = {"edgecolor": colour, "linewidth": 2.6}
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h, boxstyle=style, facecolor="white", **kind
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h, boxstyle=style, facecolor=colour, alpha=fill
        )
    )
    say(ax, x, y, text, INK, size, **more)


def arrow(ax, a, b, colour, width=3.0, **more):
    """An arrow from point a to point b."""
    kind = {
        "arrowstyle": "-|>",
        "mutation_scale": 26,
        "shrinkA": 0,
        "shrinkB": 0,
        **more,
    }
    ax.add_patch(FancyArrowPatch(a, b, color=colour, linewidth=width, **kind))


def call():
    """Part 1: the share up, the call down."""
    q = data("call")["quoted"]
    up, down = q[1]["spy"] - q[0]["spy"], q[1]["call"] - q[0]["call"]
    fig, ax = canvas("One night, two directions", bare=True)
    ax.plot([0.8, 11.2], [2.5, 2.5], color=MUTED, lw=2)
    for x, change, colour, name in (
        (3.4, up, GREEN, "a share of SPY"),
        (8.6, down, MAGENTA, "a call on SPY"),
    ):
        ax.add_patch(
            Rectangle((x - 1.1, 2.5), 2.2, change * 1.15, facecolor=colour, alpha=0.88)
        )
        say(
            ax,
            x,
            2.5 + change * 1.15 + (0.35 if change > 0 else -0.35),
            f"{'+' if change > 0 else '−'}${abs(change):.2f}",
            colour,
            34,
        )
        say(ax, x, 2.5 + (-0.35 if change > 0 else 0.35), name, INK, 23)
    return fig


def two_dates():
    """Part 2: every evening's answer arrives one trading day later."""
    fig, ax = canvas("An evening’s answer is known one trading day later", bare=True)
    names = ["18", "19", "20", "21", "24", "25", "26"]
    for i, name in enumerate(names):
        x = 1.1 + i * 1.5
        late = i == 6
        colour = MAGENTA if late else BLUE
        box(ax, x, 1.5, 1.05, 0.8, name, colour, 0.3 if late else 0.14, 26)
        if i < 6:
            arrow(
                ax, (x, 2.0), (x + 1.42, 2.0), BLUE, 3, connectionstyle="arc3,rad=-0.75"
            )
    arrow(
        ax,
        (10.1, 2.0),
        (11.5, 2.0),
        MAGENTA,
        3,
        connectionstyle="arc3,rad=-0.75",
        linestyle=(0, (3, 2)),
    )
    ax.plot([10.75, 10.75], [0.55, 4.0], color=AMBER, lw=4, ls=(0, (3, 1.6)))
    say(ax, 10.6, 4.35, "tonight: nothing past this line", AMBER, 23, ha="right")
    say(ax, 1.1, 0.65, "February 2020", MUTED, 20, ha="center", fontweight="normal")
    say(ax, 4.9, 3.35, "answers that have arrived", BLUE, 23)
    return fig


def six_examples():
    """Part 3: three out of six leave a wide range of rates."""
    fig, ax = canvas("Three big moves in six days. How sure can we be?")
    r = np.linspace(0, 1, 401)
    belief = r**3 * (1 - r) ** 3 * 140
    grid = (np.cumsum(belief) - belief / 2) / belief.sum()
    low, high = np.interp([0.05, 0.95], grid, r)
    inside = (r >= low) & (r <= high)
    ax.fill_between(r[inside], belief[inside], color=BLUE, alpha=0.2)
    ax.plot(r, belief, color=BLUE, lw=5)
    ax.plot([0.5, 0.5], [0.95, 140 / 64], color=PURPLE, lw=4, ls=(0, (3, 1.6)))
    say(ax, 0.5, 2.42, "the forecast: 50%", PURPLE, 23)
    say(
        ax,
        0.5,
        0.6,
        f"90% of our belief\nlies between {low:.0%} and {high:.0%}",
        INK,
        21,
    )
    ax.set(
        xlim=(0, 1), ylim=(0, 2.7), xlabel="how often a big move comes in this market"
    )
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_yticks([])
    return fig


def two_knobs():
    """Part 4: the price of a forecast is lowest at the true chance."""
    p, q = 0.625, np.linspace(0.02, 0.98, 400)
    loss = -p * np.log(q) - (1 - p) * np.log(1 - q)
    fig, ax = canvas("Say what you believe: nothing else is cheaper")
    ax.plot(q, loss, color=PURPLE, lw=6)
    best = -p * np.log(p) - (1 - p) * np.log(1 - p)
    ax.scatter([p], [best], s=420, color=GREEN, zorder=4)
    say(ax, p, best - 0.18, "forecast 62.5%, true chance 62.5%", GREEN, 23)
    for start in (0.12, 0.93):
        y = -p * np.log(start) - (1 - p) * np.log(1 - start)
        ax.scatter([start], [y], s=260, color=AMBER, zorder=4)
        end = start + (0.13 if start < p else -0.09)
        z = -p * np.log(end) - (1 - p) * np.log(1 - end)
        arrow(ax, (start, y + 0.12), (end, z + 0.12), AMBER, 4)
    ax.set(
        xlim=(0, 1),
        ylim=(0.35, 2.2),
        xlabel="your forecast",
        ylabel="average price of being wrong",
    )
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_yticks([0.5, 1, 1.5, 2])
    ax.grid(visible=False)
    return fig


def make_a_table():
    """Part 5: a sealed machine and the table it prints."""
    fig, ax = canvas("A machine nobody can open prints the practice tables", bare=True)
    ax.add_patch(
        FancyBboxPatch(
            (0.5, 0.45),
            6.0,
            4.3,
            boxstyle="round,pad=0,rounding_size=0.25",
            facecolor="#F4F5F8",
            edgecolor=MUTED,
            linewidth=3,
        )
    )
    box(ax, 3.5, 3.95, 1.9, 0.85, "state", MUTED, 0.1, 24)
    box(ax, 1.9, 1.5, 1.9, 0.85, "gauge", BLUE, 0.16, 24)
    box(ax, 5.1, 1.5, 1.9, 0.85, "lamp", AMBER, 0.16, 24)
    arrow(ax, (3.1, 3.45), (2.2, 2.0), MUTED, 4)
    arrow(ax, (3.9, 3.45), (4.8, 2.0), MUTED, 4)
    say(ax, 1.55, 2.85, "misreads\n1 in 4", MUTED, 18, fontweight="normal")
    say(ax, 5.45, 2.85, "wiring:\nhidden", MAGENTA, 18)
    arrow(ax, (6.8, 2.6), (7.7, 2.6), INK, 4)
    for j, name in enumerate(("gauge", "lamp")):
        say(ax, 8.75 + 1.7 * j, 4.35, name, MUTED, 21)
    for i, (gauge, lamp) in enumerate(((0, "0"), (1, "1"), (1, "?"))):
        y = 3.5 - 1.05 * i
        last = lamp == "?"
        box(ax, 8.75, y, 1.4, 0.82, str(gauge), MAGENTA if last else BLUE, 0.14, 26)
        box(
            ax,
            10.45,
            y,
            1.4,
            0.82,
            lamp,
            MAGENTA if last else AMBER,
            0.32 if last else 0.14,
            26,
        )
    return fig


def attention():
    """Part 6: six days vote, and the near ones are louder."""
    vix = np.array([14.83, 14.38, 15.56, 17.08, 25.03, 27.85])
    answer = np.array([0, 0, 1, 1, 1, 0])
    e = np.exp(-np.abs(vix - 27.56) / 5)
    w = e / e.sum()
    fig, ax = canvas(f"Six days vote on tonight, and the forecast is {w @ answer:.1%}")
    ax.bar(
        range(6), w, width=0.68, color=[AMBER if a else BLUE for a in answer], alpha=0.9
    )
    for i, v in enumerate(w):
        say(ax, i, v + 0.025, f"{v:.0%}", INK, 21)
    ax.set_xticks(
        range(6), [f"{d} Feb\nVIX {v}" for d, v in zip((18, 19, 20, 21, 24, 25), vix)]
    )
    ax.set(ylim=(0, 0.6), ylabel="weight of the vote")
    ax.set_yticks([0, 0.2, 0.4, 0.6], ["0", "20%", "40%", "60%"])
    say(ax, 0.9, 0.5, "a big move followed", AMBER, 23)
    say(ax, 0.9, 0.42, "a quiet day followed", BLUE, 23)
    return fig


def freeze():
    """Part 7: the forecasts of the trained network against the exact answers."""
    t = data("training")
    first, last = t["checkpoints"][2], t["checkpoints"][-1]
    fig, ax = canvas(
        f"{last['step']:,} updates later: {100 * last['gap']:.1f} points from exact"
    )
    ax.plot([0, 1], [0, 1], color=GREEN, lw=4, ls=(0, (3, 1.6)))
    ax.scatter(t["exact"], first["p"], s=60, color=MUTED, alpha=0.3, linewidths=0)
    ax.scatter(t["exact"], last["p"], s=80, color=PURPLE, alpha=0.6, linewidths=0)
    say(ax, 0.02, 0.97, f"grey: after {first['step']} updates", MUTED, 22, ha="left")
    say(ax, 0.02, 0.86, "purple: at the end", PURPLE, 22, ha="left")
    ax.set(
        xlim=(-0.03, 1.03),
        ylim=(-0.04, 1.06),
        xlabel="exact chance",
        ylabel="the network says",
    )
    marks = [0, 0.25, 0.5, 0.75, 1]
    ax.set_xticks(marks, [f"{m:.0%}" for m in marks])
    ax.set_yticks(marks, [f"{m:.0%}" for m in marks])
    return fig


def shuffle():
    """Part 8: two harmless edits, two that are not, for two models."""
    s = {r["edit"]: r for r in data("causilo")["symmetries"]}
    names = [
        "original",
        "reverse whole rows",
        "shuffle the labels only",
        "swap two columns everywhere",
    ]
    words = ["as it was", "rows\nreversed", "answers\nshuffled", "columns\nswapped"]
    fig, ax = canvas("The same table, rearranged. Who notices?")
    x = np.arange(4)
    for k, (key, colour, name) in enumerate(
        (
            ("reader", MAGENTA, "our small reader"),
            ("causilo", PURPLE, "Causilo 1.5 Light"),
        )
    ):
        v = [s[n][key] for n in names]
        ax.bar(x + (k - 0.5) * 0.38, v, width=0.36, color=colour, alpha=0.9)
        for i, p in enumerate(v):
            say(ax, i + (k - 0.5) * 0.38, p + 0.022, f"{p:.0%}", colour, 20)
        say(ax, 0.1, 0.5 - 0.07 * k, name, colour, 24)
    ax.set_xticks(x, words)
    ax.set(ylim=(0, 0.58), ylabel="chance of a big move")
    ax.set_yticks([0, 0.2, 0.4], ["0", "20%", "40%"])
    return fig


def cell():
    """Part 9: one cell, its column and its row."""
    fig, ax = canvas("What is usual here? What else happened tonight?", bare=True)
    d = data("days")["days"][:7]
    heads = ["VIX", "move", "average", "return"]
    for j, name in enumerate(heads):
        say(ax, 3.55 + 2.35 * j, 5.0, name, MUTED, 20)
    for i, r in enumerate(d):
        y, last = 4.45 - 0.62 * i, i == 6
        say(
            ax,
            1.25,
            y,
            "tonight" if last else f"{int(r['date'][8:])} Feb",
            MAGENTA if last else MUTED,
            20,
        )
        values = [
            f"{r['vix']:.2f}",
            f"{abs(r['today']):.2f}",
            f"{r['trailing']:.2f}",
            f"{r['today']:+.2f}".replace("-", "−"),
        ]
        for j, v in enumerate(values):
            colour, fill = (MUTED, 0.03)
            if j == 0:
                colour, fill = BLUE, 0.22
            if last:
                colour, fill = MAGENTA, 0.16
            if last and j == 0:
                fill = 0.55
            box(ax, 3.55 + 2.35 * j, y, 2.05, 0.5, v, colour, fill, 20)
    arrow(ax, (2.28, 4.6), (2.28, 1.0), BLUE, 5)
    arrow(ax, (3.2, 0.25), (11.4, 0.25), MAGENTA, 5)
    return fig


def causilo():
    """Part 10: from a cell to a forecast."""
    fig, ax = canvas("Four columns, 275 million weights, one forecast", bare=True)
    stops = [
        ("27.56", "tonight’s VIX", 1.0, MAGENTA),
        ("41", "value, rank,\nwaves", 1.5, BLUE),
        ("256", "a list, read\n8 times down\nand across", 2.3, BLUE),
        ("1,024", "one list for\nthe evening", 3.1, PURPLE),
    ]
    x = 1.15
    for i, (big, small, h, colour) in enumerate(stops):
        box(ax, x, 3.0, 1.75, h, big, colour, 0.2, 29)
        say(ax, x, 3.0 - h / 2 - 0.62, small, MUTED, 18, fontweight="normal")
        arrow(ax, (x + 0.95, 3.0), (x + 1.45, 3.0), INK, 4)
        x += 2.38
    p = data("causilo")["answers"][0]["light"]
    say(ax, 10.85, 3.1, f"{p:.1%}", PURPLE, 40)
    say(ax, 10.85, 2.35, "chance of\na big move", MUTED, 18, fontweight="normal")
    return fig


def trust():
    """Part 11: twelve losses on the same dates."""
    s = data("forecasts")["table"]["2024-25"]["scores"]
    names = {
        "logistic_rate": "four features and the count",
        "vix": "VIX alone: 2 numbers",
        "causilo_all": "Causilo: 275 million weights",
        "causilo_light_all": "Causilo Light",
        "logistic": "four features",
        "reader7": "our small reader",
        "tabicl_all": "TabICL",
        "causilo_light_64": "Causilo Light, 64 evenings",
        "trees": "boosted trees",
        "causilo_64": "Causilo, 64 evenings",
        "rate64": "the plain count",
        "tabicl_64": "TabICL, 64 evenings",
    }
    order = sorted(names, key=lambda n: -s[n][0])
    fig, ax = canvas("502 evenings: 275 million weights tie with two")
    fig.subplots_adjust(left=0.36, bottom=0.13)
    for i, n in enumerate(order):
        colour = {"vix": GREEN, "causilo_all": PURPLE}.get(n, "#B9BEC9")
        ax.plot([0.47, s[n][0]], [i, i], color=RULE, lw=2, zorder=1)
        ax.scatter(
            [s[n][0]],
            [i],
            s=330 if colour != "#B9BEC9" else 170,
            color=colour,
            zorder=3,
        )
        if colour != "#B9BEC9":
            say(ax, s[n][0] + 0.0022, i, f"{s[n][0]:.3f}", colour, 21, ha="left")
    ax.set_yticks(range(12), [names[n] for n in order], fontsize=17)
    for tick, n in zip(ax.get_yticklabels(), order):
        if n in ("vix", "causilo_all"):
            tick.set(color={"vix": GREEN, "causilo_all": PURPLE}[n], fontweight="bold")
    ax.grid(visible=False)
    ax.set(
        xlim=(0.474, 0.543), ylim=(-0.7, 11.6), xlabel="average loss, lower is better"
    )
    return fig


def trade():
    """Part 12: what the call pays on its last day."""
    c = data("call")
    paid, strike, end = c["quoted"][0]["call"], c["strike"], 680.59
    fig, ax = canvas("Above the strike, and still too dear")
    s = np.array([560, strike, 740])
    result = np.maximum(s - strike, 0) - paid
    ax.axhline(0, color=MUTED, lw=2)
    ax.plot(s, result, color=PURPLE, lw=6)
    ax.scatter([end], [end - strike - paid], s=420, color=MAGENTA, zorder=4)
    say(
        ax,
        end - 5,
        end - strike - paid - 1,
        f"the real last day: −${abs(end - strike - paid):.2f}",
        MAGENTA,
        23,
        ha="right",
    )
    ax.scatter([strike + paid], [0], s=200, color=INK, zorder=4)
    say(ax, strike + paid - 3, 11, f"even at ${strike + paid:.2f}", INK, 21, ha="right")
    ax.set(
        xlim=(560, 740),
        ylim=(-105, 58),
        xlabel="SPY on the last day of the call",
        ylabel="result per share",
    )
    ax.set_xticks(
        [560, 600, 640, 680, 720], [f"${v}" for v in (560, 600, 640, 680, 720)]
    )
    ax.set_yticks([-90, -45, 0, 45], ["−$90", "−$45", "0", "$45"])
    return fig


COVERS = [
    call,
    two_dates,
    six_examples,
    two_knobs,
    make_a_table,
    attention,
    freeze,
    shuffle,
    cell,
    causilo,
    trust,
    trade,
]


def main() -> None:
    """Draw the covers named by part number, or all of them."""
    for part in [int(a) for a in sys.argv[1:]] or range(1, 13):
        with plt.rc_context(STYLE):
            fig = COVERS[part - 1]()
            fig.savefig(POSTS / SLUGS[part - 1] / "cover.png", dpi=100)
        plt.close("all")
        print("wrote", SLUGS[part - 1])


if __name__ == "__main__":
    main()
