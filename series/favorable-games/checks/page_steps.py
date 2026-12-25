"""Write the browser steps for one page of the series, from the page's own source.

    .venv/bin/python series/favorable-games/checks/page_steps.py <slug> > steps.json
    SHOTS=<folder> series/favorable-games/checks/page_shots.sh steps.json http://localhost:8765/posts/<slug>/

A page that is no post is named by its folder: `page_steps.py series/favorable-games/variables`,
with the address http://localhost:8765/series/favorable-games/variables/.

steps-play.json checks a page that holds a table of random variables and a play lab. A story
page has neither, so this script reads which figures, tables and labs the page does have. The
steps check the maths, the cross-references, the width of every table and formula, the two
lines of series navigation, every image and every lab. They also take a picture of the cover,
of each figure and of each lab, at its defaults and with every slider at its far end.

Closed boxes stay closed for the first checks, as a reader finds the page. Then every named
place inside one is reached through its link, which must open the box (`WK.goTo` in
widget-kit/kit.js), and the widths are measured again with every box open.

At the end the page is loaded again, and controls.js presses every button and moves every slider of
every lab, as a reader would. It names the ones that change nothing or never come on.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]

slug = sys.argv[1]
page = REPO / "posts" / slug / "index.qmd"
if not page.exists():
    # a page of the series folder, named by its folder
    page = REPO / slug / "index.qmd"
    slug = slug.strip("/").replace("/", "-")
source = page.read_text()
shared = {
    step.get("label"): step
    for step in json.loads((HERE / "steps-play.json").read_text())
}

figures = re.findall(r"^#\| label: (fig-[\w-]+)$", source, flags=re.M)
figures += re.findall(r"\{#(fig-[\w-]+)[ }]", source)
# a lab is mounted from a module, such as coinLab() or nLab("1.1"), or written on the page (WK.frame)
labs = len(re.findall(r"^\w+(?:Lab|Game)\(", source, flags=re.M)) + source.count(
    "WK.frame("
)

steps = [
    {"wait": 9000},
    shared["unpin the page header"],
    shared["math"],
    shared["xrefs"],
    shared["wide"],
    {
        "label": "series navigation",
        "eval": "JSON.stringify({top: (document.querySelector('.series-nav-top') || {}).textContent, "
        "bottom: [...document.querySelectorAll('.series-nav-bottom a')].map(a => a.textContent + ' -> ' + a.getAttribute('href'))})",
    },
    {
        "label": "images",
        "eval": "JSON.stringify((() => { const all = [...document.querySelectorAll('main img')]; "
        "return {images: all.length, broken: all.filter(i => !i.naturalWidth).map(i => i.getAttribute('src'))}; })())",
    },
    {
        "label": "headings",
        "eval": "JSON.stringify([...document.querySelectorAll('main h2')].map(h => h.textContent.trim()))",
    },
    {
        "label": "labs",
        "eval": "JSON.stringify((() => { const all = [...document.querySelectorAll('.widget-container')]; "
        "all.forEach((e, i) => { e.id = 'fg-lab-' + i; }); "
        "return {expected: LABS, frames: all.length, labs: all.map(e => ({title: (e.querySelector('.widget-title') || {}).textContent, "
        "svgs: e.querySelectorAll('svg').length, sliders: e.querySelectorAll('input[type=range]').length, "
        "tiles: [...e.querySelectorAll('.widget-stat')].map(t => t.textContent.trim().replace(/\\s+/g, ' ').slice(0, 60)), "
        "nan: [...e.querySelectorAll('text, td, .widget-stat')].filter(c => /NaN|undefined|Infinity/.test(c.textContent)).length}))}; })())".replace(
            "LABS", str(labs)
        ),
    },
    {
        "label": "links into closed boxes",
        "eval": "JSON.stringify((() => { const boxes = [...document.querySelectorAll('.callout-collapse:not(.show)')]; "
        "const inside = boxes.flatMap(b => [...b.querySelectorAll('[id]')].filter(e => !e.closest('svg')).map(e => e.id)).filter(i => /^(tbl|fig|eq)-|^[a-z-]+$/.test(i)); "
        "const problems = []; "
        "for (const id of inside) { boxes.forEach(b => b.classList.remove('show')); "
        "const e = document.getElementById(id); if (!WK.goTo(id) || !e.getClientRects().length) problems.push(id); } "
        "const named = boxes.filter(b => b.closest('.callout')?.id); "
        "for (const b of named) { boxes.forEach(x => x.classList.remove('show')); "
        "const id = b.closest('.callout').id; if (!WK.goTo(id) || !b.classList.contains('show')) problems.push(id); inside.push(id); } "
        "boxes.forEach(b => b.classList.add('show')); window.dispatchEvent(new Event('resize')); "
        "return {closed: boxes.length, places: inside.length, problems}; })())",
    },
    {**shared["wide"], "label": "wide, with every box open"},
]
if "(./cover.png)" in source:
    steps.append({"shot": "main img", "file": f"SHOTDIR/{slug}-cover.png"})
for figure in dict.fromkeys(figures):
    steps.append({"shot": f"#{figure}", "file": f"SHOTDIR/{slug}-{figure}.png"})
for i in range(labs):
    steps.append({"shot": f"#fg-lab-{i}", "file": f"SHOTDIR/{slug}-lab-{i}.png"})
if labs:
    steps.append(
        {
            "label": "every slider at its far end",
            "eval": "JSON.stringify([...document.querySelectorAll('.widget-container')].map(e => { "
            "e.querySelectorAll('input[type=range]').forEach(s => { s.value = s.max; s.dispatchEvent(new Event('input', {bubbles: true})); }); "
            "return {tiles: [...e.querySelectorAll('.widget-stat')].map(t => t.textContent.trim().replace(/\\s+/g, ' ').slice(0, 60)), "
            "nan: [...e.querySelectorAll('text, td, .widget-stat')].filter(c => /NaN|undefined|Infinity/.test(c.textContent)).length}; }))",
        }
    )
    for i in range(labs):
        steps.append(
            {"shot": f"#fg-lab-{i}", "file": f"SHOTDIR/{slug}-lab-{i}-far.png"}
        )
    # At the far end one slider can rightly switch another off, and a button can work that was dead
    # when the page opened. So the controls are tried on a page that has just been loaded again.
    steps += [
        {
            "label": "the page is loaded again",
            "eval": "setTimeout(() => location.reload(), 50), 'yes'",
        },
        {"wait": 9000},
        {
            "label": "the labs are back",
            "eval": "(async () => { const count = () => document.querySelectorAll('.widget-container').length; "
            "for (let t = 0; t < 30000 && count() < LABS; t += 250) await new Promise(done => setTimeout(done, 250)); "
            "return JSON.stringify({labs: count(), problems: count() < LABS ? ['LABS labs expected'] : []}); })()".replace(
                "LABS", str(labs)
            ),
        },
        {
            "label": "every control does something",
            "eval": (HERE / "controls.js").read_text(),
        },
    ]

print(json.dumps(steps, indent=1))
