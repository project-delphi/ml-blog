"""How long the series takes to read, page by page and route by route.

Counts the prose words that stand open on a page (``scripts/wordcount.py`` says what a
word is) and divides by 200 a minute, Quarto's own speed. A closed box does not count: a
reader opens it on purpose. Labs and exercises do not count either, and the landing page
says so. Two of its claims are checked here: the number of pages on each of its three
routes, and "about ten minutes" for a page. The script also checks that the boxes of a
page open and close in pairs. A box that never closes swallows the rest of its page, and
nothing else complains.

    .venv-favorable-games/bin/python series/favorable-games/checks/reading_time.py          # parts and routes
    .venv-favorable-games/bin/python series/favorable-games/checks/reading_time.py --pages  # every page too
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SERIES = ROOT / "series" / "favorable-games"
sys.path.insert(0, str(ROOT / "scripts"))
import wordcount  # noqa: E402

SPEED = 200  # words a minute
CLOSED = re.compile(r'^\s*:{3,}\s*\{[^}]*\.callout[^}]*collapse="true"[^}]*\}')
ENTRY = re.compile(r"^- part: ([\d.]+)\n(?:  .*\n)*?  slug: ([\w-]+)", re.M)

# The routes of the landing page's table, in its order. A whole number is a whole part.
ROUTES = {
    "use the rule": "1.1 1.3 1.5 2.1 2.2 8.1 8.2 8.3 8.4 8.6 9.1 9.2 9.3 9.4 9.7",
    "see why hardly anyone gets far ahead of it": "1 3 4",
    "read all of it": "1 2 3 4 5 6 7 8 9 10 11",
}


def pages() -> dict[str, str]:
    """Every page's number and slug, in reading order."""
    return dict(ENTRY.findall((SERIES / "parts.yml").read_text()))


def open_text(text: str) -> str:
    """The post without its closed boxes. Divs inside a box go with it."""
    out, fence, depth = [], None, 0
    for line in text.splitlines():
        m = wordcount.FENCE.match(line)
        if fence:
            if m and line.strip() == fence:
                fence = None
        elif m:
            fence = m.group(1)
        elif d := wordcount.DIV.match(line):
            if depth:
                depth += 1 if d.group(2) else -1
                continue
            if CLOSED.match(line):
                depth = 1
                continue
        if not depth:
            out.append(line)
    assert depth == 0, "a box that never closes"
    return "\n".join(out)


def unpaired(text: str) -> bool:
    """Whether some box of the page is opened and never closed, or closed twice."""
    depth, fence = 0, None
    for line in text.splitlines():
        m = wordcount.FENCE.match(line)
        if fence:
            if m and line.strip() == fence:
                fence = None
        elif m:
            fence = m.group(1)
        elif d := wordcount.DIV.match(line):
            depth += 1 if d.group(2) else -1
            if depth < 0:
                return True
    return depth != 0


def open_words(slug: str) -> int:
    path = ROOT / "posts" / slug / "index.qmd"
    return wordcount.count_text(open_text(path.read_text()), path.parent).total


def expand(route: str, numbers: list[str]) -> list[str]:
    out = []
    for item in route.split():
        out += (
            [item] if "." in item else [n for n in numbers if n.split(".")[0] == item]
        )
    return out


def main(argv: list[str]) -> int:
    slugs = pages()
    broken = [
        number
        for number, slug in slugs.items()
        if unpaired((ROOT / "posts" / slug / "index.qmd").read_text())
    ]
    if broken:
        print("FAIL a box that never closes, or closes twice, on", ", ".join(broken))
        return 1
    words = {number: open_words(slug) for number, slug in slugs.items()}
    if "--pages" in argv:
        for number, slug in slugs.items():
            print(
                f"{number:>5}  {words[number]:6,} words  {words[number] / SPEED:4.0f} min  {slug}"
            )
        print()
    for part in dict.fromkeys(n.split(".")[0] for n in slugs):
        own = [words[n] for n in slugs if n.split(".")[0] == part]
        print(
            f"Part {part:>2}: {len(own)} pages, {sum(own):6,} words, {sum(own) / SPEED / 60:4.1f} hours"
        )
    print()
    landing = (SERIES / "index.qmd").read_text()
    wrong = 0
    for name, route in ROUTES.items():
        route = expand(route, list(slugs))
        total = sum(words[n] for n in route)
        row = next((r for r in landing.splitlines() if r.startswith(f"| **{name}")), "")
        found = row.endswith(f"| {len(route)} |")
        wrong += not found
        print(
            f"{name}: {len(route)} pages, {total:,} words, {total / SPEED / 60:.1f} hours"
            f"  [{'ok' if found else 'NOT what the landing page says'}]"
        )
    mean = sum(words.values()) / len(words) / SPEED
    fair = (
        "about ten minutes" in landing.replace("\n", " ")
        and 9 <= mean <= 11.5
        and max(words.values()) / SPEED < 15.5
    )
    wrong += not fair
    print(f"a page: {mean:.0f} minutes on average  [{'ok' if fair else 'NOT ok'}]")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
