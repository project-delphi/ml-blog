"""Count the prose words in Quarto posts, the way a length limit means them.

Counted:

- body text, headings, list items and hand-written table cells;
- figure and table captions: ``#| fig-cap:`` / ``#| tbl-cap:`` in code cells, and
  the caption of a Markdown image (the ``cover.png`` line is skipped: it repeats
  the title);
- callouts, including a ``title="..."``, and the text of ``{{< include >}}``
  files, expanded where they are included;
- an inline expression (`` `{python} x` ``), inline code, inline maths and a
  cross-reference (``@fig-x``) as one word each, since each renders as one token.

Not counted: YAML front matter, fenced code and raw blocks, cell options other
than captions (``fig-alt`` included), HTML comments and tags, display maths,
shortcodes (``{{< series-nav >}}`` writes navigation, not prose; a
``{{< series-link 2 >}}`` counts as the words it renders), citations
(``[@key]``), and everything from a ``References`` heading or a ``#refs`` div on.

A word is a whitespace-separated token containing a letter or digit; dashes
between words separate them. Stdlib only, like check_posts.py.

    python3 scripts/wordcount.py posts/<slug>/index.qmd [more ...] [--limit 1000]
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

FRONT_MATTER = re.compile(r"\A---\n.*?\n---[ \t]*\n", re.S)
INCLUDE = re.compile(r"\{\{<\s*include\s+(\S+?)\s*>\}\}")
COMMENT = re.compile(r"<!--.*?-->", re.S)
DISPLAY_MATH = re.compile(r"\$\$.*?\$\$", re.S)
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
DIV = re.compile(r"^\s*(:{3,})\s*(.*?)\s*$")
REFERENCES = re.compile(r"^#{1,6}\s+(References|Bibliography)\b", re.I)
CAPTION = re.compile(r"^\s*(?:#|//)\|\s*(fig-cap|tbl-cap)\s*:\s*(.*)$")
CAPTION_ITEM = re.compile(r"^\s*(?:#|//)\|\s+-\s+(.*)$")
TITLE_ATTR = re.compile(r'title\s*=\s*"([^"]*)"')

INLINE = [
    (
        re.compile(r"!\[([^\]]*)\]\(([^)\s]*)[^)]*\)(\{[^}]*\})?"),
        None,
    ),  # images: handled apart
    (re.compile(r'\{\{<\s*series-link\s+(\d+)\s+text="([^"]*)"\s*>\}\}'), r" \2 "),
    (re.compile(r"\{\{<\s*series-link\s+(\d+)\s*>\}\}"), r" Part \1 "),
    (re.compile(r"\{\{<.*?>\}\}"), " "),  # other shortcodes
    (re.compile(r"`[^`\n]+`"), " X "),  # inline code and inline expressions
    (re.compile(r"(?<!\\)\$[^$\n]+?\$"), " X "),  # inline maths
    (re.compile(r"\[([^\]]*)\]\([^)]*\)"), r"\1"),  # links keep their text
    (re.compile(r"\[-?@[^\]]*\]"), " "),  # bracketed citations
    (re.compile(r"(?<![\w@])@(fig|tbl|eq|sec|lst)-[\w-]+"), " X "),  # cross-references
    (re.compile(r"(?<![\w@])-?@[\w:.-]+"), " "),  # bare citations
    (re.compile(r"\{[#.][^}]*\}"), " "),  # pandoc attributes
    (re.compile(r"<[^>\n]+>"), " "),  # inline HTML
    (re.compile(r"[—–]"), " "),  # dashes separate words
]
IMAGE = INLINE[0][0]


@dataclass
class Count:
    body: int = 0
    captions: int = 0
    callouts: int = 0

    @property
    def total(self) -> int:
        return self.body + self.captions + self.callouts


def words(text: str) -> int:
    return sum(1 for tok in text.split() if any(c.isalnum() for c in tok))


def clean(line: str) -> tuple[str, str]:
    """Return (prose, image captions) for one Markdown line."""
    captions = []

    def image(m: re.Match) -> str:
        if not m.group(2).endswith("cover.png"):
            captions.append(m.group(1))
        return " "

    line = IMAGE.sub(image, line)
    for pattern, repl in INLINE[1:]:
        line = pattern.sub(repl, line)
    return line, " ".join(clean(c)[0] for c in captions)


def expand_includes(text: str, base: Path, depth: int = 0) -> str:
    if depth > 10:
        raise RecursionError(f"include nesting too deep under {base}")

    def sub(m: re.Match) -> str:
        target = m.group(1)
        if target.startswith("/"):  # Quarto reads a leading slash as the project root
            root = next(
                (d for d in (base, *base.parents) if (d / "_quarto.yml").exists()), base
            )
            path = (root / target.lstrip("/")).resolve()
        else:
            path = (base / target).resolve()
        if not path.exists():
            raise FileNotFoundError(f"include not found: {m.group(1)} (from {base})")
        return expand_includes(path.read_text(encoding="utf-8"), path.parent, depth + 1)

    return INCLUDE.sub(sub, text)


def strip_outside_fences(text: str) -> str:
    """Drop comments and display maths from the prose only.

    Run over the whole text, the ``$$`` of a shell variable or a Makefile line
    inside a code cell would pair with a later ``$$`` in the prose and delete
    everything between, closing fence included.
    """
    out, prose = [], []
    fence: str | None = None

    def flush():
        if prose:
            chunk = "\n".join(prose)
            out.append(DISPLAY_MATH.sub(" ", COMMENT.sub(" ", chunk)))
            prose.clear()

    for line in text.splitlines():
        m = FENCE.match(line)
        if fence:
            out.append(line)
            if (
                m
                and m.group(1)[0] == fence[0]
                and len(m.group(1)) >= len(fence)
                and not line.strip()[len(m.group(1)) :].strip()
            ):
                fence = None
        elif m:
            flush()
            fence = m.group(1)
            out.append(line)
        else:
            prose.append(line)
    flush()
    return "\n".join(out)


def count_text(text: str, base: Path = Path(".")) -> Count:
    text = FRONT_MATTER.sub("", text, count=1)
    text = expand_includes(text, base)
    text = strip_outside_fences(text)

    out = Count()
    fence: str | None = None
    divs: list[str] = []  # "callout", "refs" or "other", innermost last
    pending_caption_list = False
    for line in text.splitlines():
        m = FENCE.match(line)
        if fence:
            if (
                m
                and m.group(1)[0] == fence[0]
                and len(m.group(1)) >= len(fence)
                and not line.strip()[len(m.group(1)) :].strip()
            ):
                fence = None
                continue
            cap = CAPTION.match(line)
            if cap:
                value = cap.group(2).strip()
                pending_caption_list = value == ""
                out.captions += words(clean(value.strip("\"'"))[0])
            elif pending_caption_list and CAPTION_ITEM.match(line):
                out.captions += words(
                    clean(CAPTION_ITEM.match(line).group(1).strip("\"'"))[0]
                )
            else:
                pending_caption_list = False
            continue
        if m:
            fence = m.group(1)
            continue

        d = DIV.match(line)
        if d:
            attrs = d.group(2)
            if attrs:  # an opening fence
                kind = (
                    "callout"
                    if ".callout" in attrs
                    else "refs"
                    if "#refs" in attrs
                    else "other"
                )
                divs.append(kind)
                title = TITLE_ATTR.search(attrs)
                if kind == "callout" and title:
                    out.callouts += words(clean(title.group(1))[0])
            elif divs:
                divs.pop()
            continue
        if "refs" in divs:
            continue
        if REFERENCES.match(line):
            break

        prose, captions = clean(line)
        out.captions += words(captions)
        if "callout" in divs:
            out.callouts += words(prose)
        else:
            out.body += words(prose)
    return out


def count_file(path: Path) -> Count:
    if path.is_dir():
        path = path / "index.qmd"
    return count_text(path.read_text(encoding="utf-8"), path.parent)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "paths", nargs="+", type=Path, help="index.qmd files or post folders"
    )
    ap.add_argument(
        "--limit", type=int, help="exit 1 if any post exceeds this many words"
    )
    args = ap.parse_args(argv)

    over = []
    print(f"{'post':48} {'body':>6} {'capt':>6} {'callo':>6} {'total':>6}")
    for p in args.paths:
        c = count_file(p)
        name = (p if p.is_dir() else p.parent).name
        flag = ""
        if args.limit is not None and c.total > args.limit:
            over.append(name)
            flag = f"  over by {c.total - args.limit}"
        print(
            f"{name:48} {c.body:6d} {c.captions:6d} {c.callouts:6d} {c.total:6d}{flag}"
        )
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
