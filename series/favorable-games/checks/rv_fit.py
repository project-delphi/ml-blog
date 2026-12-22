r"""Do the tables of random variables fit the page? Measured without rendering the posts.

    .venv/bin/python series/favorable-games/checks/rv_fit.py [slug ...]

Each table is cut out of its post's .qmd, turned into HTML by the pinned Quarto's pandoc, dropped
into an already rendered series page, typeset by that page's MathJax and measured against the
main column. That takes about twenty seconds for every table, where a render takes two minutes a
page. A line starts with WIDE when a table is wider than the column, and then the exit code is 1.

Each column lists its width and the width of its widest formula, which can't wrap. The headers
of the variance and SD columns hold those columns at about 114 and 118 px, and every cell has
34 px of padding, so the widest formulas of the first three columns may add up to about 460 px
in a column of 799. A longer formula splits into two maths spans at a top-level =, + or x:
`${V_k = (1 + f)^{H_k}}$ ${{} \times (1 - f)^{1 - H_k}}$`.
"""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
PANDOC = Path.home() / ".local/share/quarto/1.6.40/bin/tools/aarch64/pandoc"
HOST = "http://localhost:8765/posts/favorable-games-growth-rate/"

sys.path.insert(0, str(HERE))
from rv_tables import POSTS  # noqa: E402


def table_html(slug):
    """The post's table of random variables, header to caption, as pandoc writes it."""
    lines = (REPO / "posts" / slug / "index.qmd").read_text().split("\n")
    head = next(i for i, ln in enumerate(lines) if ln.startswith("| Random variable,"))
    cap = next(i for i in range(head, len(lines)) if "{#tbl-rv}" in lines[i])
    rows = [ln for ln in lines[head:cap] if ln.startswith("|")]
    markdown = "\n".join(rows) + "\n\n" + lines[cap].replace("{#tbl-rv}", "") + "\n"
    return subprocess.run(
        [str(PANDOC), "-f", "markdown", "-t", "html", "--mathjax"],
        input=markdown,
        capture_output=True,
        text=True,
        check=True,
    ).stdout


MEASURE = """(async () => {
  const main = document.querySelector('main');
  const room = main.getBoundingClientRect().width;
  const out = [];
  for (const [slug, html] of TABLES) {
    const box = document.createElement('div');
    box.innerHTML = html;
    box.querySelectorAll('table').forEach(t => t.classList.add('table', 'caption-top'));
    main.appendChild(box);
    await MathJax.typesetPromise([box]);
    const table = box.querySelector('table');
    const rows = [...table.querySelectorAll('tbody tr')];
    const cols = [...table.querySelectorAll('thead th')].map((th, j) => {
      let widest = 0, row = -1;
      rows.forEach((r, i) => (r.children[j] ? r.children[j].querySelectorAll('mjx-container') : []).forEach(m => {
        const w = m.getBoundingClientRect().width;
        if (w > widest) { widest = w; row = i; }
      }));
      return [Math.round(th.getBoundingClientRect().width), Math.round(widest), row];
    });
    out.push({slug, room: Math.round(room), width: Math.round(table.getBoundingClientRect().width), cols});
    box.remove();
  }
  return JSON.stringify(out);
})()"""


def main():
    slugs = sys.argv[1:] or [slug for slug, _ in POSTS]
    tables = [[slug, table_html(slug)] for slug in slugs]
    steps = [
        {"wait": 9000},
        {"label": "fit", "eval": MEASURE.replace("TABLES", json.dumps(tables))},
    ]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "steps.json"
        path.write_text(json.dumps(steps))
        run = subprocess.run(
            [str(HERE / "page_shots.sh"), str(path), HOST],
            capture_output=True,
            text=True,
            env={**os.environ, "PORT": os.environ.get("PORT", "9441"), "SHOTS": tmp},
        )
    found = [line for line in run.stdout.splitlines() if line.startswith("fit: ")]
    if not found:
        print(run.stdout[-2000:], run.stderr[-2000:])
        return 2
    bad = 0
    for table in json.loads(found[0][len("fit: ") :]):
        wide = table["width"] > table["room"] + 1
        bad += wide
        cols = "  ".join(f"{th}/{widest}@{row}" for th, widest, row in table["cols"])
        print(
            f"{'WIDE' if wide else 'fits'} {table['width']:4} of {table['room']}  {table['slug']}: {cols}"
        )
    print(
        f"{len(tables) - bad} of {len(tables)} tables fit (column width / widest formula @ its row)"
    )
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
