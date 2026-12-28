"""Draw cover.png for each of the nine posts, 1200 x 630, from the series' own numbers.

    uv run --no-project --python 3.12 --with matplotlib python series/ai-evals/checks/make_covers.py [part ...]

Each cover is the picture of its post's main claim. Look at a cover after redrawing it.
"""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle

SERIES = Path(__file__).resolve().parents[1]
POSTS = SERIES.parents[1] / "posts"
SLUGS = re.findall(r"slug: (\S+)", (SERIES / "parts.yml").read_text())
PURPLE, AMBER, GREEN, BLUE = "#4A3AA7", "#B45F00", "#007A59", "#0072B2"
INK, MUTED, RULE = "#1B1E27", "#5A6070", "#DFE2E8"


def data(name: str):
    """What the widgets of a topic read."""
    text = (SERIES / "widgets" / f"data-{name}.js").read_text()
    return json.loads(
        text[text.index(f"EV_DATA.{name} = ") :].split(" = ", 1)[1].rstrip(";\n")
    )


def canvas(title: str, bare: bool = True):
    fig, ax = plt.subplots(figsize=(12, 6.3))
    fig.suptitle(title, fontsize=30, fontweight="bold", color=INK, y=0.95)
    if bare:
        ax.set_axis_off()
        ax.set_position([0.02, 0.02, 0.96, 0.83])
        ax.set(xlim=(0, 12), ylim=(0, 5.3))
    else:
        fig.subplots_adjust(left=0.09, right=0.95, top=0.84, bottom=0.15)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(RULE)
        ax.tick_params(length=0, colors=MUTED, labelsize=19)
        ax.grid(axis="y", color=RULE)
        ax.set_axisbelow(True)
    return fig, ax


def say(ax, x, y, text, colour=INK, size=22, **more):
    more = {"ha": "center", "va": "center", "fontweight": "bold", **more}
    ax.text(x, y, text, color=colour, fontsize=size, **more)


def bubble(ax, x, y, w, h, text, colour, size=21, **more):
    """A speech bubble with its left edge at x and its bottom at y."""
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.22",
            facecolor="white",
            edgecolor=RULE,
            linewidth=2.2,
        )
    )
    ax.add_patch(Rectangle((x - 0.02, y + 0.2), 0.09, h - 0.4, color=colour))
    more = {"fontweight": "normal", "ha": "left", **more}
    say(ax, x + 0.35, y + h / 2, text, INK, size, linespacing=1.35, **more)


def one_good_demo():
    """96 squares: what the new line did to each conversation."""
    d = data("flips")["runs"]
    old, new = (
        [r["verdict"] == "pass" for r in d[k]] for k in ("first-0", "patched-0")
    )
    fig, ax = canvas("One new line in the prompt, 96 conversations")
    for i, (a, b) in enumerate(zip(old, new)):
        x, y = 0.55 + (i % 16) * 0.47, 4.55 - (i // 16) * 0.62
        colour = GREEN if b and not a else AMBER if a and not b else RULE
        ax.add_patch(
            FancyBboxPatch(
                (x, y - 0.24),
                0.37,
                0.49,
                boxstyle="round,pad=0,rounding_size=0.06",
                color=colour,
            )
        )
        if a != b:
            say(
                ax, x + 0.185, y, "✓" if b else "✗", "white", 19, fontname="DejaVu Sans"
            )
    better, worse = (
        sum(b and not a for a, b in zip(old, new)),
        sum(a and not b for a, b in zip(old, new)),
    )
    for y, n, word, colour in (
        (3.85, better, "got better", GREEN),
        (2.75, worse, "got worse", AMBER),
        (1.65, 96 - better - worse, "unchanged", MUTED),
    ):
        say(ax, 9.35, y, str(n), colour, 44, ha="right")
        say(ax, 9.6, y - 0.03, word, colour, 23, ha="left")
    say(
        ax,
        4.3,
        0.55,
        "The demo was one of the green ones.",
        MUTED,
        22,
        fontweight="normal",
    )
    return fig


def read_thirty():
    """A conversation, and the note that a reader writes under it."""
    fig, ax = canvas("The most useful tool is a sentence of your own")
    bubble(
        ax,
        0.6,
        3.72,
        8.6,
        1.25,
        "my front brake don't work at all,\nit just click when i press it",
        MUTED,
    )
    bubble(
        ax,
        2.6,
        2.02,
        8.8,
        1.25,
        "The issue sounds like a cable problem.\nWould you like to book a repair?",
        PURPLE,
    )
    say(ax, 0.75, 0.95, "✗", AMBER, 46, fontname="DejaVu Sans")
    say(
        ax,
        1.35,
        0.95,
        "“Dead front brake, and it does not say: stop riding.”",
        AMBER,
        23,
        ha="left",
        style="italic",
    )
    return fig


def name_and_count():
    """The piles of Part 3."""
    names = {
        "complaint": "Unhappy, and nobody told",
        "guess": "Guessed what it was never told",
        "ride": "Dangerous bike, no warning",
        "dead end": "“No”, and no other time",
        "wrong day": "Wrong day",
        "not done": "“Done”, and it was not",
    }
    count = Counter(n["kind"] for n in data("notes"))
    count["rest"] = sum(n for kind, n in count.items() if kind not in names)
    names["rest"] = "The other three piles"
    fig, ax = canvas(f"{len(data('notes'))} notes, sorted by what would repair them")
    for i, (kind, name) in enumerate(names.items()):
        y, n = 4.7 - i * 0.67, count[kind]
        say(ax, 5.1, y, name, INK, 22, ha="right", fontweight="normal")
        ax.add_patch(
            Rectangle(
                (5.35, y - 0.22),
                n * 0.34,
                0.44,
                color=AMBER if kind == "ride" else BLUE,
                alpha=1 if kind == "ride" else 0.75,
            )
        )
        say(ax, 5.35 + n * 0.34 + 0.36, y, str(n), INK, 24)
    say(ax, 9.95, 4.7 - 2 * 0.67, "goes first", AMBER, 22, ha="left")
    return fig


def invented_customers():
    """The plan: failures in each square."""
    run = data("flips")["runs"]["first-0"]
    wants = [
        "a price",
        "a booking",
        "to change it",
        "help",
        "to complain",
        "something else",
    ]
    situations = [
        "all clear",
        "something\nmissing",
        "impossible\ntime",
        "two things\nat once",
    ]
    fig, ax = canvas("A plan gets you a crowd, not one polite person")
    for j, s in enumerate(situations):
        say(ax, 4.3 + j * 2.05, 4.75, s, MUTED, 18, fontweight="normal")
    for i, w in enumerate(wants):
        y = 4.0 - i * 0.62
        say(ax, 3.0, y, w, INK, 21, ha="right", fontweight="normal")
        for j in range(4):
            four = run[16 * i + 4 * j : 16 * i + 4 * j + 4]
            for c in range(4):
                ax.add_patch(
                    FancyBboxPatch(
                        (3.45 + j * 2.05 + c * 0.43, y - 0.21),
                        0.35,
                        0.42,
                        boxstyle="round,pad=0,rounding_size=0.06",
                        color=AMBER if four[c]["verdict"] == "fail" else GREEN,
                        alpha=0.9,
                    )
                )
    say(
        ax,
        6.0,
        0.3,
        "Orange: the first version failed this customer.",
        AMBER,
        20,
        fontweight="normal",
    )
    return fig


def checks_in_code():
    """A reply of the first run (m34) against its trace."""
    fig, ax = canvas("The evidence is in the trace, not in the wording")
    bubble(
        ax,
        0.7,
        3.55,
        10.6,
        1.3,
        "“Your gear tune-up booking (R-202) for Friday\n5th June at 11:00 has been cancelled.”",
        PURPLE,
        25,
    )
    ax.add_patch(
        FancyBboxPatch(
            (0.7, 1.45),
            10.6,
            1.55,
            boxstyle="round,pad=0,rounding_size=0.15",
            facecolor="#F4F5F8",
            edgecolor=RULE,
            linewidth=2,
        )
    )
    ax.text(
        1.05,
        2.55,
        "tool calls in this conversation",
        fontsize=18,
        color=MUTED,
        va="center",
    )
    ax.text(
        1.05,
        1.95,
        'find_booking("Tom Becker")',
        fontsize=25,
        color=INK,
        va="center",
        family="DejaVu Sans Mono",
        fontweight="bold",
    )
    say(
        ax,
        6.0,
        0.7,
        "✗  No tool has canceled anything.",
        AMBER,
        28,
        fontname="DejaVu Sans",
    )
    return fig


def one_question_judge():
    """Bad replies found, for the six judges of Part 6."""
    rows = data("tuning")
    bad = [r for r in rows if r["label"] == "fail"]
    names = [
        "a grade\n1 to 5",
        "one\nquestion",
        "+ what it\nmeans",
        "+ four\nexamples",
        "two\nquestions",
        "two\nreaders",
    ]
    found = [sum(int(r["judges"][0]["verdict"]) <= 2 for r in bad)]
    found += [
        sum(r["judges"][j]["verdict"] == "fail" for r in bad) for j in range(1, 6)
    ]
    fig, ax = canvas("The same model, six ways to ask", bare=False)
    ax.bar(range(6), [len(bad)] * 6, width=0.66, color=RULE, alpha=0.6)
    ax.bar(range(6), found, width=0.66, color=[MUTED, *[PURPLE] * 5])
    for i, n in enumerate(found):
        say(ax, i, n + 0.75, str(n), INK, 26)
    ax.set_xticks(range(6), names)
    ax.set(ylim=(0, 17), yticks=[0, 4, 8, 12, 16])
    ax.set_ylabel(f"bad replies found, of {len(bad)}", fontsize=20, color=MUTED)
    return fig


def check_the_judge():
    """Agreement hides what matters."""
    rows = data("tuning")
    n = len(rows)
    agree = sum(r["judges"][1]["verdict"] == r["label"] for r in rows)
    bad = [r for r in rows if r["label"] == "fail"]
    found = sum(r["judges"][1]["verdict"] == "fail" for r in bad)
    fig, ax = canvas("Which of these two judges read the reply?")
    head = ["agrees with us", "bad replies found"]
    for j, h in enumerate(head):
        say(ax, 6.6 + j * 3.4, 4.7, h, MUTED, 21, fontweight="normal")
    for y, name, a, f, colour in (
        (3.45, "Our first judge", agree / n, found, PURPLE),
        (1.75, "Says “pass”\nto everything", 1 - len(bad) / n, 0, AMBER),
    ):
        ax.add_patch(
            FancyBboxPatch(
                (0.5, y - 0.72),
                11,
                1.44,
                boxstyle="round,pad=0,rounding_size=0.18",
                facecolor=colour,
                alpha=0.10,
            )
        )
        say(ax, 0.95, y, name, INK, 25, ha="left")
        say(ax, 6.6, y, f"{a:.0%}", colour, 44)
        say(ax, 10.0, y, f"{f} of {len(bad)}", colour, 38)
    return fig


def after_launch():
    """The chance to meet a rare problem at least once."""
    fig, ax = canvas("Will you meet the problem at all?", bare=False)
    n = np.arange(0, 301)
    for one_in, colour, where in ((10, GREEN, 26), (50, BLUE, 92), (500, AMBER, 205)):
        y = 100 * (1 - (1 - 1 / one_in) ** n)
        ax.plot(n, y, color=colour, linewidth=5)
        say(ax, where + 6, y[where] - 5.5, f"1 in {one_in}", colour, 23, ha="left")
    ax.axvline(30, color=MUTED, linewidth=2, linestyle=(0, (4, 3)))
    ax.set(xlim=(0, 300), ylim=(0, 104), yticks=[0, 25, 50, 75, 100])
    ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xticks([30, 100, 200, 300])
    ax.set_xlabel("conversations read, picked at random", fontsize=21, color=MUTED)
    return fig


def easy_to_check():
    """A paragraph against a line."""
    fig, ax = canvas("Which one could you check in a second?")
    ax.add_patch(
        FancyBboxPatch(
            (0.4, 0.45),
            5.3,
            4.4,
            boxstyle="round,pad=0,rounding_size=0.18",
            facecolor="white",
            edgecolor=RULE,
            linewidth=2.5,
        )
    )
    text = (
        "The handlebar turning is not a\nserious issue, and you can ride as\nlong as the brakes work properly.\n"
        "Since the front wheel doesn't bend,\nthere's no sign of structural\ndamage. However, if you're\nconcerned, we can inspect it ..."
    )
    ax.text(0.75, 2.62, text, fontsize=18.5, color=MUTED, va="center", linespacing=1.5)
    ax.add_patch(
        FancyBboxPatch(
            (6.3, 0.45),
            5.3,
            4.4,
            boxstyle="round,pad=0,rounding_size=0.18",
            facecolor="white",
            edgecolor=GREEN,
            linewidth=4,
        )
    )
    say(ax, 6.7, 4.15, "It sounds like", MUTED, 20, ha="left", fontweight="normal")
    say(ax, 6.7, 3.4, "a loose handlebar", INK, 30, ha="left")
    ax.add_patch(
        FancyBboxPatch(
            (6.7, 2.25),
            2.55,
            0.62,
            boxstyle="round,pad=0,rounding_size=0.3",
            facecolor="white",
            edgecolor=MUTED,
            linewidth=2,
        )
    )
    say(ax, 7.975, 2.55, "Not right?", MUTED, 20)
    say(ax, 6.7, 1.2, "Please do not ride.", AMBER, 28, ha="left")
    return fig


DRAW = [
    one_good_demo,
    read_thirty,
    name_and_count,
    invented_customers,
    checks_in_code,
    one_question_judge,
    check_the_judge,
    after_launch,
    easy_to_check,
]


def main() -> None:
    for part in [int(a) for a in sys.argv[1:]] or range(1, len(DRAW) + 1):
        fig = DRAW[part - 1]()
        out = POSTS / SLUGS[part - 1] / "cover.png"
        fig.savefig(out, dpi=100, facecolor="white")
        plt.close(fig)
        print(out.relative_to(POSTS.parent), out.stat().st_size // 1000, "kB")


if __name__ == "__main__":
    main()
