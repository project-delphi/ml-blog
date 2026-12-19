"""Build the two downloads of the 1961 edition: one Quarto file and one PDF.

    make edition-downloads

`index.qmd` is the edition as a page of the site. It leans on the site for its theme, and
it links to the parts of the series by relative paths. This script writes a copy that stands
alone, `breiman-1961.qmd`: its own front matter, absolute links, and the two figures inside
the file as data URIs, so that one file renders to HTML or PDF on any machine with Quarto.
It then renders that copy to `breiman-1961.pdf`, in a folder outside the project so that the
site's `_quarto.yml` plays no part.

Both outputs are committed. The site serves them as plain resources, so a project render and
CI never need LaTeX. Run this again whenever `index.qmd` changes; the standard library is
enough, and the PDF needs the LaTeX that `quarto install tinytex` provides.
"""

from __future__ import annotations

import base64
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = "https://project-delphi.github.io/ml-blog"
STEM = "breiman-1961"

FRONT_MATTER = r"""---
title: "Optimal Gambling Systems for Favorable Games"
subtitle: "Leo Breiman (1961), set anew"
author:
  - name: "L. Breiman"
    affiliations: "University of California, Los Angeles"
format:
  html:
    toc: true
    embed-resources: true
  pdf:
    documentclass: article
    papersize: letter
    geometry: margin=1.1in
    fontsize: 11pt
    colorlinks: true
    fig-pos: "H"
    include-in-header:
      text: |
        \usepackage{caption}
        \captionsetup[figure]{labelformat=empty}
---
"""


def standalone(source: str) -> str:
    """Return the edition as one self-contained Quarto document."""
    end = source.index("\n---\n", 4) + len("\n---\n")
    body = source[end:]

    # The page offers these very files; the files themselves need no such line.
    body, cut = re.subn(r"\n>\n> \[[^\n]*\]\{\.edition-downloads\}\n", "\n", body)
    if cut != 1:
        raise SystemExit(
            "expected exactly one .edition-downloads paragraph in index.qmd"
        )
    body = body.replace("reset for reading on screen", "set anew")

    # Relative links work only inside the site.
    body = body.replace("](../../../posts/", f"]({SITE}/posts/")
    body = body.replace("](../)", f"]({SITE}/series/favorable-games/)")
    left = re.findall(r"\]\(\.\.?/[^)]*\)", body)
    if left:
        raise SystemExit(f"relative links left in the standalone copy: {left}")

    for name in ("figure-1.png", "figure-2.png"):
        if body.count(f"]({name})") != 1:
            raise SystemExit(f"expected exactly one use of {name}")
        data = base64.b64encode((HERE / name).read_bytes()).decode("ascii")
        body = body.replace(f"]({name})", f"](data:image/png;base64,{data})")

    # LaTeX refuses an align environment inside $$ ... $$. Left bare, it is right for
    # LaTeX, and pandoc hands a bare math environment to MathJax for HTML.
    body, bare = re.subn(
        r"\$\$\n(\\begin\{align\}.*?\\end\{align\})\n\$\$", r"\1", body, flags=re.S
    )
    if bare != source.count(r"\begin{align}"):
        raise SystemExit("an align environment is not on its own lines inside $$")

    return FRONT_MATTER + body


def main() -> None:
    quarto = sys.argv[1] if len(sys.argv) > 1 else "quarto"
    text = standalone((HERE / "index.qmd").read_text(encoding="utf-8"))
    qmd = HERE / f"{STEM}.qmd"
    qmd.write_text(text, encoding="utf-8")
    print(f"wrote {qmd.relative_to(HERE.parents[2])}")

    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(qmd, tmp)
        subprocess.run(
            [quarto, "render", f"{STEM}.qmd", "--to", "pdf"], cwd=tmp, check=True
        )
        shutil.copy(Path(tmp) / f"{STEM}.pdf", HERE / f"{STEM}.pdf")
    print(f"wrote {(HERE / f'{STEM}.pdf').relative_to(HERE.parents[2])}")


if __name__ == "__main__":
    main()
