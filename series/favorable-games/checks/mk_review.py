"""Build the folder that an independent reviewer reads: the page as a reader sees it, its
pictures, and the brief.

    .venv-favorable-games/bin/python series/favorable-games/checks/mk_review.py <config.json> <out>

The config holds: slug, which (one sentence), pictures (screenshot -> name), shots (folder of
the screenshots), picture_notes, earlier (what the reader already knows), problems. The text
comes from the frozen record, so render the post first. The brief is review_brief.md with the
config's texts filled in, and it is written next to the folder as <out>.brief.md.
"""

import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def unescape(line):
    """Undo pandoc's escapes outside inline maths."""
    bits = re.split(r"(?<!\\)(\$[^$]*(?<!\\)\$)", line)
    return "".join(
        b if b.startswith("$") else re.sub(r"\\([,.$])", r"\1", b) for b in bits
    )


def page(slug):
    """The post as the reader sees it: no setup code, no widget source, no page furniture."""
    record = (
        REPO / "_freeze/posts" / slug / "index" / "execute-results" / "html.json"
    ).read_text()
    front, body = re.match(
        r"---\n(.*?)\n---\n(.*)", json.loads(record)["result"]["markdown"], flags=re.S
    ).groups()
    title, subtitle = (
        re.search(rf'^{key}: "(.*)"$', front, flags=re.M).group(1)
        for key in ("title", "subtitle")
    )
    body = re.sub(r"^\{\{< series-nav \w+ >\}\}\n", "", body, flags=re.M)
    body = re.sub(r"^```\{=html\}\n.*?^```\n", "", body, flags=re.S | re.M)
    kept, labs = [], 0
    for block in re.split(r"(^```[^\n]*\n.*?^```\n)", body, flags=re.S | re.M):
        if block.startswith("```{ojs}"):
            if "WK.frame" in block or "frame.root" in block:
                labs += 1
                kept.append(
                    f"**[INTERACTIVE LAB {labs} stands here. The files lab*.png show it.]**\n"
                )
            elif re.search(r"^playLab\(", block, flags=re.M):
                kept.append(
                    "**[THE PLAY LAB stands here. The files play-*.png show it.]**\n"
                )
            continue
        if block.startswith("``` {.python .cell-code}") and "plt." in block:
            continue
        kept.append(block)
    lines, display = [], False
    for line in "".join(kept).split("\n"):
        if line.strip().startswith("$$"):
            if line.strip().count("$$") < 2:
                display = not display
            lines.append(line)
        else:
            lines.append(line if display else unescape(line))
    body = "\n".join(lines)
    body = re.sub(
        r"index_files/figure-html/(fig-[\w-]+)-output-1\.png", r"\1.png", body
    )
    return f"# {title}\n\n*{subtitle}*\n\n" + re.sub(r"\n{3,}", "\n\n", body)


if __name__ == "__main__":
    cfg = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    text = page(cfg["slug"])
    (out / "page.md").write_text(text)
    shutil.copy(REPO / "posts" / cfg["slug"] / "cover.png", out / "cover.png")
    for source, name in cfg["pictures"].items():
        shutil.copy(Path(cfg["shots"]) / source, out / name)
    brief = (HERE / "review_brief.md").read_text()
    for key, value in {
        "REVIEWDIR": str(out),
        "WHICHPART": cfg["which"],
        "PICTURES": cfg["picture_notes"],
        "EARLIERPARTS": cfg["earlier"],
        "PROBLEMS": cfg["problems"],
    }.items():
        brief = brief.replace(key, value)
    out.with_name(out.name + ".brief.md").write_text(brief)
    words = len(re.sub(r"```.*?```|\$\$.*?\$\$", "", text, flags=re.S).split())
    print(words, "words outside code;", sorted(p.name for p in out.iterdir()))
