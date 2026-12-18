"""Write checks/steps-partN.json, the page checks and pictures of one part, for page_shots.sh.

    .venv-favorable-games/bin/python series/favorable-games/checks/mk_steps.py 3

The first step reports problems only: an empty list means that the formulas, references,
pictures and widths of the page are fine.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WIDE = (
    "(() => { const m = document.querySelector('main').getBoundingClientRect().width;"
    " return [...document.querySelectorAll('mjx-container[display], main table, main figure, .widget-container')]"
    ".filter(e => e.scrollWidth > m + 1 || e.getBoundingClientRect().width > m + 1)"
    ".map(e => 'too wide: ' + e.textContent.trim().slice(0, 40)); })()"
)
PROBLEMS = (
    "JSON.stringify((() => { const out = []; const main = document.querySelector('main');"
    " document.querySelectorAll('mjx-merror, .mjx-merror').forEach(e => out.push('math error: ' + e.textContent.slice(0, 60)));"
    " [...main.querySelectorAll('p, li, td')].filter(p => /\\$[^$]*[\\\\_^{][^$]*\\$/.test(p.textContent)).forEach(p => out.push('raw TeX: ' + p.textContent.slice(0, 80)));"
    " (main.textContent.match(/\\?@\\w[\\w-]*/g) || []).forEach(r => out.push('unresolved: ' + r));"
    " [...main.querySelectorAll('figure img, .cell-output img')].filter(i => !i.naturalWidth).forEach(i => out.push('no picture: ' + i.src));"
    f" out.push(...{WIDE});"
    " return {problems: out, formulas: document.querySelectorAll('mjx-container').length,"
    " refs: document.querySelectorAll('main a.quarto-xref').length, pictures: main.querySelectorAll('figure img').length,"
    " labs: document.querySelectorAll('.widget-container').length}; })())"
)
TILES = "JSON.stringify([...document.querySelectorAll('.widget-stat-value')].map(e => e.textContent))"
UNPIN = (
    "(() => { document.querySelectorAll('.fixed-top, #quarto-header')"
    ".forEach(e => { e.style.position = 'absolute'; }); return 'ok'; })()"
)
OPEN_BOXES = (
    "(() => { const b = document.querySelectorAll('.callout-collapse');"
    " b.forEach(e => e.classList.add('show')); return b.length + ' boxes opened'; })()"
)


def shot(selector, name):
    return {"shot": selector, "file": f"SHOTDIR/{name}.png"}


def lab(label, sliders=None, press=None):
    """Set the lab's sliders by their labels, press a button by its text, and read the tiles."""
    js = "(() => { "
    if press:
        js += (
            "[...document.querySelectorAll('.widget-toggle-btn')]"
            f".find(b => b.textContent === {json.dumps(press)}).click(); "
        )
    for name, value in (sliders or {}).items():
        js += (
            "{ const i = [...document.querySelectorAll('input[type=range]')]"
            f".find(e => e.getAttribute('aria-label') === {json.dumps(name)});"
            f" i.value = {value}; i.dispatchEvent(new Event('input')); }} "
        )
    return {"label": f"lab: {label}", "eval": js + f"return {TILES}; }})()"}


N, G = "Tosses so far, n", "Gambler number"
PARTS = {
    3: [
        *[
            shot(f"#{i}", f"part3-{i}")
            for i in ("tbl-allin", "fig-line", "tbl-doubling", "tbl-onetoss", "tbl-two")
        ],
        shot(".callout-tip", "part3-try"),
        lab("as it opens"),
        shot(".widget-container", "part3-lab-start"),
        lab("gambler 10 after five tosses", {N: 5, G: 10}),
        shot(".widget-container", "part3-lab-ten"),
        lab(
            "doubling, gambler 10 after five",
            {N: 5, G: 10},
            "Doubling the bet, on credit",
        ),
        shot(".widget-container", "part3-lab-doubling"),
    ],
}


def steps(part):
    return [
        {"wait": 9000},
        {"label": "page", "eval": PROBLEMS},
        {"label": "unpin the page header", "eval": UNPIN},
        *PARTS[part],
        {"label": "boxes", "eval": OPEN_BOXES},
        {"wait": 400},
        {"label": "page with the boxes open", "eval": PROBLEMS},
    ]


if __name__ == "__main__":
    part = int(sys.argv[1])
    rows = [" " + json.dumps(s, ensure_ascii=False) for s in steps(part)]
    (HERE / f"steps-part{part}.json").write_text("[\n" + ",\n".join(rows) + "\n]\n")
    print(len(rows), "steps")
