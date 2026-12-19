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


N, G, RIVAL = "Tosses so far, n", "Gambler number", "Rival number"
# Part 5's sliders count steps: coin 0 is 51%, and toss 12 of the list is 100,000.
COIN, READ = "The coin's chance of heads", "Read the numbers after toss"
# Part 6's sliders too: goal 0 is $10, 50 is $1,000,000, 110 is $1 trillion; stake 9 is 19%.
GOAL, STAKE = "The goal, starting from $1", "Your gambler always stakes"
# Part 7's sliders. Set the money before the bet: it decides how far the bet can go.
LEFT, HEADS = "Tosses left", "The coin lands heads"
HOLD, BET = "You hold", "Your own bet"
# Part 8's sliders. The first one counts the steps: 0 is 10 trees, 5 is 100, 11 is 1,000, 13 is 3,000.
TREES, SHARE = "Number of trees", "Your share of the full bet"
# Part 9's sliders. The stake counts in percent.
FROM, TO, MINE = "First year", "Last year", "Your stake"
# Part 10's slider, in percent. The other controls of that lab are buttons.
OPTIONS = "Your share in options"
PARTS = {
    3: [
        *[
            shot(f"#{i}", f"part3-{i}")
            for i in (
                "tbl-allin",
                "fig-line",
                "tbl-doubling",
                "tbl-onetoss",
                "tbl-two",
                "fig-tree",
            )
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
    4: [
        *[
            shot(f"#{i}", f"part4-{i}")
            for i in (
                "tbl-ever",
                "tbl-freeze",
                "tbl-trader",
                "fig-trader",
                "tbl-bounds",
                "tbl-climbs",
            )
        ],
        shot(".callout-tip", "part4-try"),
        lab("as it opens, rival 84"),
        shot(".widget-container", "part4-lab-start"),
        lab("rival 9", {RIVAL: 9}),
        shot(".widget-container", "part4-lab-nine"),
        lab("rival 9, levels closer together", {RIVAL: 9}, "0.8 to 1"),
        shot(".widget-container", "part4-lab-close"),
        lab("rival 120, levels further apart", {RIVAL: 120}, "0.5 to 2"),
        shot(".widget-container", "part4-lab-far"),
    ],
    5: [
        *[
            shot(f"#{i}", f"part5-{i}")
            for i in (
                "tbl-sitting",
                "fig-shortfall",
                "tbl-shortfall",
                "tbl-sums",
                "tbl-blocks",
                "tbl-splitter",
                "tbl-interest",
                "tbl-learner-game",
                "tbl-learner",
                "tbl-all",
            )
        ],
        shot(".callout-tip", "part5-try"),
        lab("as it opens, 60% coin, toss 1,000"),
        shot(".widget-container", "part5-lab-start"),
        lab("60% coin, toss 100,000", {READ: 12}),
        shot(".widget-container", "part5-lab-late"),
        lab("52% coin, toss 100,000", {COIN: 1}),
        shot(".widget-container", "part5-lab-52"),
        lab("90% coin, toss 100,000", {COIN: 39}),
        shot(".widget-container", "part5-lab-90"),
    ],
    6: [
        *[
            shot(f"#{i}", f"part6-{i}")
            for i in (
                "fig-race",
                "tbl-bill",
                "fig-delays",
                "tbl-times",
                "tbl-all",
            )
        ],
        shot(".callout-tip", "part6-try"),
        lab("as it opens, $1,000,000, your gambler stakes 30%"),
        shot(".widget-container", "part6-lab-start"),
        lab("a goal of $1 trillion", {GOAL: 110}),
        shot(".widget-container", "part6-lab-trillion"),
        lab("a goal of $10", {GOAL: 0}),
        shot(".widget-container", "part6-lab-ten"),
        lab("$1,000,000, a stake of 19%", {GOAL: 50, STAKE: 9}),
        shot(".widget-container", "part6-lab-19"),
    ],
    7: [
        *[
            shot(f"#{i}", f"part7-{i}")
            for i in (
                "tbl-tickets",
                "fig-staircase",
                "tbl-play",
                "tbl-stones",
                "fig-stones",
                "fig-sawtooth",
                "tbl-coins",
                "tbl-kelly",
                "fig-cushion",
                "tbl-time",
                "tbl-far",
            )
        ],
        shot(".callout-tip", "part7-try"),
        lab("as it opens, $300 and a bet of $100"),
        shot(".widget-container", "part7-lab-start"),
        lab("the 90% coin", {HEADS: 90}),
        shot(".widget-container", "part7-lab-90"),
        lab("60% again, a bet of $50", {HEADS: 60, BET: 50}),
        lab("a bet of $50.50", {BET: 50.5}),
        lab("a bet of $200", {BET: 200}),
        shot(".widget-container", "part7-lab-200"),
        lab("$500, five tosses, a bet of $187.50", {LEFT: 5, HOLD: 500, BET: 187.5}),
        shot(".widget-container", "part7-lab-five"),
        lab("$500, four tosses", {LEFT: 4}),
    ],
    8: [
        *[
            shot(f"#{i}", f"part8-{i}")
            for i in (
                "tbl-splits",
                "tbl-five",
                "tbl-penalties",
                "tbl-closer",
                "fig-days",
                "tbl-score",
                "fig-money",
                "tbl-long",
                "fig-trees",
                "tbl-ten",
                "tbl-confidence",
                "tbl-sure",
                "tbl-half",
                "tbl-repair",
                "fig-shares",
            )
        ],
        shot(".callout-tip", "part8-try"),
        lab("as it opens, 100 trees and the full bet"),
        shot(".widget-container", "part8-lab-start"),
        lab("1,000 trees", {TREES: 11}),
        shot(".widget-container", "part8-lab-1000"),
        lab("1,000 trees, half of the bet", {SHARE: 50}),
        shot(".widget-container", "part8-lab-1000-half"),
        lab("3,000 trees, the full bet", {TREES: 13, SHARE: 100}),
        shot(".widget-container", "part8-lab-3000"),
        lab("10 trees, a tenth of the bet", {TREES: 0, SHARE: 10}),
        shot(".widget-container", "part8-lab-10"),
        lab("a share of 0", {SHARE: 0}),
    ],
    9: [
        *[
            shot(f"#{i}", f"part9-{i}")
            for i in (
                "fig-history",
                "tbl-loan",
                "fig-hill",
                "fig-decades",
                "tbl-decades",
                "tbl-forty",
                "tbl-belief",
                "fig-moves",
                "tbl-wild",
                "tbl-crashes",
                "tbl-test",
            )
        ],
        shot(".callout-tip", "part9-try"),
        lab("as it opens, all years and 265%"),
        shot(".widget-container", "part9-lab-start"),
        lab("1993 to 1999, 630%", {TO: 1999, MINE: 630}),
        shot(".widget-container", "part9-lab-1999"),
        lab("2000 to 2009, still 630%", {TO: 2009, FROM: 2000}),
        shot(".widget-container", "part9-lab-2009"),
        lab(
            "all years, 135%, less when it is wild",
            {TO: 2026, FROM: 1993, MINE: 135},
            "less when it is wild",
        ),
        shot(".widget-container", "part9-lab-wild"),
        lab("one year, 2008, 700%", {FROM: 2008, TO: 2008, MINE: 700}),
        shot(".widget-container", "part9-lab-2008"),
    ],
    10: [
        *[
            shot(f"#{i}", f"part10-{i}")
            for i in (
                "tbl-payoff",
                "fig-januaries",
                "fig-hole",
                "tbl-longshots",
                "tbl-build",
                "tbl-lens",
                "tbl-swing",
                "tbl-insurance",
                "tbl-split",
                "tbl-same",
                "tbl-price",
                "tbl-crash",
                "tbl-mistake",
                "tbl-test",
            )
        ],
        shot(".callout-tip", "part10-try"),
        lab("as it opens, January, 48%"),
        shot(".widget-container", "part10-lab-start"),
        lab("90%", {OPTIONS: 90}),
        lab("100%", {OPTIONS: 100}),
        shot(".widget-container", "part10-lab-hole"),
        lab("48%, the rest in stocks", {OPTIONS: 48}, "stocks"),
        shot(".widget-container", "part10-lab-stocks"),
        lab("back to the savings account", {}, "the savings account"),
        lab("strike 110%, January, 43%", {OPTIONS: 43}, "110%"),
        shot(".widget-container", "part10-lab-110"),
        lab("strike 110%, April, 43%", {}, "April"),
        shot(".widget-container", "part10-lab-april"),
    ],
}

# What stands inside a closed box gets its picture after the boxes have been opened.
IN_BOXES = {
    5: [shot("#tbl-leak", "part5-tbl-leak")],
    6: [shot("#fig-best", "part6-fig-best")],
    7: [shot("#tbl-hard", "part7-tbl-hard")],
    10: [shot("#tbl-market", "part10-tbl-market")],
}


def steps(part):
    return [
        {"wait": 9000},
        {"label": "page", "eval": PROBLEMS},
        {"label": "unpin the page header", "eval": UNPIN},
        *PARTS[part],
        {"label": "boxes", "eval": OPEN_BOXES},
        {"wait": 400},
        *IN_BOXES.get(part, []),
        {"label": "page with the boxes open", "eval": PROBLEMS},
    ]


if __name__ == "__main__":
    part = int(sys.argv[1])
    rows = [" " + json.dumps(s, ensure_ascii=False) for s in steps(part)]
    (HERE / f"steps-part{part}.json").write_text("[\n" + ",\n".join(rows) + "\n]\n")
    print(len(rows), "steps")
