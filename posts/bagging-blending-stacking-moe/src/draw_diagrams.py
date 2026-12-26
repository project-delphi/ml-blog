"""Draw one diagram per method as inline SVG, for index.qmd to include.

Writes figures/_fig-bagging.qmd, _fig-blending.qmd, _fig-stacking.qmd and
_fig-mixture.qmd. Colours are classes, styled by post.css with the site's light and dark
tokens. The mixture diagram shows a real test image with the weights that a trained gate
gave it, from cache/examples.npz, so run src/run_experiments.py first:

    .venv-ensembles/bin/python posts/bagging-blending-stacking-moe/src/draw_diagrams.py
"""

import base64
import io
from pathlib import Path

import matplotlib.image
import numpy as np

POST = Path(__file__).resolve().parents[1]
OUT = POST / "figures"
CLOTHES = ("T-shirt", "trousers", "pullover", "dress", "coat")
CLOTHES += ("sandal", "shirt", "sneaker", "bag", "boot")
SIDE, PITCH = 34, 39  # a square, and the step from one square to the next
STRIP, MEMBER, COMBINE, ANSWER = 74, 372, 566, 700  # left edge of each column
BOX = 112  # width of a member or combiner box
LAND = (-11, 0, 11)  # three arrows meet a box a little apart, so their heads stay clear


def text(x, y, words, kind="note", anchor="start"):
    return f'<text class="{kind}" x="{x}" y="{y}" text-anchor="{anchor}">{words}</text>'


def box(x, y, words, kind="box", width=BOX):
    return (
        f'<rect class="{kind}" x="{x}" y="{y}" width="{width}" height="{SIDE}" rx="6"/>'
        + text(x + width / 2, y + 22, words, "name", "middle")
    )


def strip(y, numbers, held=()):
    """Five training images; the ones in `held` train the combiner."""
    out = []
    for i, n in enumerate(numbers):
        kind = "combiner" if n in held else "member"
        x = STRIP + i * PITCH
        out.append(
            f'<rect class="{kind}" x="{x}" y="{y}" width="{SIDE}" height="{SIDE}" rx="5"/>'
            + text(x + SIDE / 2, y + 23, n, "number", "middle")
        )
    return "".join(out)


def arrow(x1, y1, x2, y2, kind="flow"):
    return f'<path class="{kind}" d="M{x1} {y1} L{x2} {y2}" marker-end="url(#TIP-{kind})"/>'


def heads(name):
    """Arrowheads, with ids of their own in each figure."""
    tips = "".join(
        f'<marker id="TIP-{kind}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" '
        f'markerHeight="6.5" orient="auto"><path class="{kind}-tip" d="M0 0 L8 4 L0 8 z"/>'
        "</marker>"
        for kind in ("flow", "learn", "reply")
    )
    return f"<defs>{tips}</defs>".replace("TIP", name)


def figure(name, height, label, parts):
    body = "\n  ".join(part.replace("#TIP", f"#{name}") for part in parts)
    svg = (
        f'<svg class="recipe" viewBox="0 0 760 {height}" role="img" aria-label="{label}">\n'
        f"  {heads(name)}\n  {body}\n</svg>"
    )
    OUT.mkdir(exist_ok=True)
    (OUT / f"_fig-{name}.qmd").write_text("```{=html}\n" + svg + "\n```\n")


STRIP_END = STRIP + 5 * PITCH - (PITCH - SIDE)
THREE = ("network", "forest", "neighbours")


def bagging():
    rows = [("redraw 1", 26, (1, 1, 3, 4, 4), "tree 1")]
    rows += [("redraw 2", 72, (2, 3, 3, 5, 5), "tree 2")]
    rows += [("redraw 50", 148, (1, 2, 4, 4, 5), "tree 50")]
    middle = 104
    parts = [
        text(STRIP, 14, "training images, redrawn"),
        text(MEMBER, 14, "members"),
        text(COMBINE, 14, "equal weights"),
    ]
    for (label, y, numbers, tree), land in zip(rows, LAND):
        parts += [
            text(STRIP - 10, y + 22, label, "note", "end"),
            strip(y, numbers),
            arrow(STRIP_END + 8, y + 17, MEMBER - 8, y + 17, "learn"),
            box(MEMBER, y, tree),
            arrow(MEMBER + BOX + 6, y + 17, COMBINE - 7, middle + land),
        ]
    parts += [
        text(STRIP + 95, 131, "⋮", "dots", "middle"),
        text(MEMBER + BOX / 2, 131, "⋮", "dots", "middle"),
        box(COMBINE, middle - 17, "average"),
        arrow(COMBINE + BOX + 4, middle, ANSWER + 6, middle),
        text(ANSWER + 12, middle + 5, "answer"),
    ]
    label = (
        "Three rows of five numbered training images. Each row is a redraw in which some "
        "numbers repeat and others are missing. Each redraw trains one tree, and the "
        "trees' answers are averaged with equal weights."
    )
    figure("bagging", 190, label, parts)


def held_out(name, height, turns, middle, learn, reply, label):
    """Blending and stacking: the members learn from blue, the combiner from orange."""
    parts = [
        text(STRIP, 14, "training images"),
        text(MEMBER, 14, "members"),
        text(COMBINE, 14, "learned weights"),
    ]
    for words, y, held in turns:
        parts.append(strip(y, (1, 2, 3, 4, 5), held))
        if words:
            parts.append(text(STRIP - 10, y + 22, words, "note", "end"))
    for member, land in zip(THREE, LAND):
        y = middle + 4 * land
        parts += [
            box(MEMBER, y - 17, member),
            arrow(MEMBER + BOX + 6, y, COMBINE - 7, middle + land, "reply"),
        ]
    start = STRIP_END + 8
    parts += [
        arrow(start, middle, MEMBER - 8, middle, "learn"),
        text(
            (start + MEMBER - 8) / 2 - 2, middle - 10, "learn", "learn-label", "middle"
        ),
        text((start + MEMBER - 8) / 2 - 2, middle + 20, learn, "learn-label", "middle"),
        box(COMBINE, middle - 17, "combiner", "box chosen"),
        text(
            COMBINE + BOX / 2, middle + 38, "learns from their", "reply-label", "middle"
        ),
        text(COMBINE + BOX / 2, middle + 55, reply, "reply-label", "middle"),
        arrow(COMBINE + BOX + 4, middle, ANSWER + 6, middle),
        text(ANSWER + 12, middle + 5, "answer"),
    ]
    figure(name, height, label, parts)


def mixture():
    """One test image: the experts answer, and the gate decides how much each counts."""
    drawn = np.load(POST / "cache" / "examples.npz")
    png = io.BytesIO()
    image = 255 - drawn["boot"].reshape(28, 28)
    matplotlib.image.imsave(png, image, cmap="gray", vmin=0, vmax=255, format="png")
    source = "data:image/png;base64," + base64.b64encode(png.getvalue()).decode()
    expert, weight, pitch, side = 226, 478, 42, 76  # left edges, row height, image size
    middle, gate = 26 + 1.5 * pitch + 17, 26 + 4 * pitch + 14
    parts = [
        text(STRIP, 14, "one image"),
        text(expert, 14, "members"),
        text(expert + BOX + 12, 14, "answers"),
        text(weight, 14, "weights", "note", "middle"),
        f'<image class="photo" x="{STRIP}" y="{middle - side / 2}" width="{side}" '
        f'height="{side}" href="{source}"/>',
    ]
    weights, chances = drawn["boot weights"], drawn["boot chances"]
    answers = [CLOTHES[k] for k in chances.argmax(axis=1)]
    final = CLOTHES[(weights @ chances).argmax()]
    for i, (share, answer) in enumerate(zip(weights, answers)):
        y = 26 + i * pitch + 17
        parts += [
            arrow(STRIP + side + 7, middle, expert - 7, y),
            box(expert, y - 17, f"expert {i + 1}"),
            text(expert + BOX + 12, y + 5, answer, "answer"),
            f'<path class="share" style="stroke-width:{1 + 9 * share:.1f}" '
            f'd="M{weight + 24} {y} L{COMBINE + 2} {middle + 5 * (i - 1.5):.1f}"/>',
            text(weight, y + 5, f"{share:.0%}", "reply-label", "middle"),
        ]
    parts += [
        arrow(STRIP + side + 7, middle, expert - 7, gate + 17),
        box(expert, gate, "gate", "box chosen"),
        f'<path class="reply" d="M{expert + BOX + 6} {gate + 17} L{weight} {gate + 17} '
        f'L{weight} {gate - 13}" marker-end="url(#TIP-reply)"/>',
        box(COMBINE, middle - 17, "average"),
        arrow(COMBINE + BOX + 4, middle, ANSWER + 6, middle),
        text(ANSWER + 12, middle + 5, final, "answer"),
    ]
    replies = [
        f"expert {i + 1} answers {answer} and gets {share:.0%} of the weight"
        for i, (share, answer) in enumerate(zip(weights, answers))
    ]
    label = (
        "One photo goes to four experts and to a gate, which sets their weights: "
        + ", ".join(replies)
        + f". The weighted average answers {final}."
    )
    figure("mixture", int(gate + 40), label, parts)


def main():
    mixture()
    bagging()
    held_out(
        "blending",
        162,
        [("", 74, {5})],
        91,
        "from 1–4",
        "answers on 5",
        "Five numbered training images in one row. A network, a forest and nearest "
        "neighbours learn from images 1 to 4. A combiner learns from the three members' "
        "answers on image 5, which they never saw.",
    )
    held_out(
        "stacking",
        218,
        [(f"turn {t}", 24 + (t - 1) * PITCH, {t}) for t in range(1, 6)],
        119,
        "from blue",
        "answers on 1–5",
        "The same five training images in five rows, one row per turn. A different image "
        "is held out in each turn. The combiner learns from the members' answers on all "
        "five held-out images.",
    )


if __name__ == "__main__":
    main()
