"""Run the Python of every post and compare what it prints with what the post shows.

    .venv-tabular-fm/bin/python series/tabular-model/checks/fences.py [slug ...]

A ```python fence is run, in the order of the page and in one namespace per post, and must
print exactly the ```{.default} block that follows it. A ```{.python} fence is a sketch and
is only checked for syntax. Code runs in the post's own folder.
"""

from __future__ import annotations

import ast
import contextlib
import io
import os
import re
import sys
from pathlib import Path

POSTS = Path(__file__).resolve().parents[3] / "posts"
FENCE = re.compile(r"^```(python|\{\.python\}|\{\.default\})\n(.*?)^```$", re.M | re.S)


def check(post: Path) -> list[str]:
    """Problems found in one post."""
    fences = FENCE.findall((post / "index.qmd").read_text())
    space: dict[str, object] = {"__name__": "__main__"}
    problems, printed = [], None
    os.chdir(post)
    for kind, code in fences:
        if kind == "{.default}":
            if printed is not None and printed.strip("\n") != code.strip("\n"):
                problems.append(f"{post.name}: the code prints\n{printed}\nnot\n{code}")
            printed = None
            continue
        ast.parse(code)
        if kind == "python":
            if printed:
                problems.append(f"{post.name}: output never shown:\n{printed}")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(compile(code, post.name, "exec"), space)
            printed = out.getvalue()  # "" still has to match an output block
    if printed:
        problems.append(f"{post.name}: output never shown:\n{printed}")
    print(post.name, len(fences), "fences")
    return problems


def main() -> None:
    """Check the posts named on the command line, or all of them."""
    names = sys.argv[1:] or [p.name for p in sorted(POSTS.glob("tabular-model-*"))]
    if missing := [n for n in names if not (POSTS / n / "index.qmd").exists()]:
        sys.exit(f"no such post: {', '.join(missing)}")
    problems = [q for n in names for q in check(POSTS / n)]
    print("\n".join(problems) or "every fence prints what its post shows")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
