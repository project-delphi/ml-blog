"""Run the five posts' own code, outside a render.

    .venv-linear-scm/bin/python series/linear-scm-mixed-effects/checks/posts.py [--prose] [part ...]

Executes every cell of each post in order, as the render does, and evaluates each inline
`{python}` expression at the place where it stands. Then it checks that a function shown in
two posts has the same code in both, and that the table on the landing page, which runs no
code, has Part 4's numbers. `--prose` prints the prose with its numbers filled in.
"""

import ast
import contextlib
import io
import os
import re
import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings(
    "ignore", message="FigureCanvasAgg is non-interactive"
)  # plt.show() outside a notebook

ROOT = Path(__file__).resolve().parents[3]
SLUGS = [
    "linear-scm-edit-the-program",
    "linear-scm-hidden-parent",
    "linear-scm-one-dial",
    "linear-scm-extra-column",
    "linear-scm-varying-effects",
]
LANDING = ROOT / "series" / "linear-scm-mixed-effects" / "index.qmd"
CELL = re.compile(r"^```\{python\}\n(.*?)^```$", re.M | re.S)
INLINE = re.compile(r"`\{python\} (.*?)`")


def source(slug: str) -> str:
    return (ROOT / "posts" / slug / "index.qmd").read_text()


def run(slug: str, quiet: bool = True) -> tuple[dict, str]:
    """The namespace a post ends with, and its prose with the inline numbers filled in."""
    text, space, prose, end = source(slug), {}, [], 0

    def fill(chunk: str) -> str:
        return INLINE.sub(lambda m: str(eval(m[1], space)), chunk)  # noqa: S307

    here = os.getcwd()
    os.chdir(ROOT / "posts" / slug)
    try:
        for cell in CELL.finditer(text):
            prose.append(fill(text[end : cell.start()]))
            out = io.StringIO()
            tree = ast.parse(cell[1])
            last = (
                tree.body[-1]
                if tree.body and isinstance(tree.body[-1], ast.Expr)
                else None
            )
            with contextlib.redirect_stdout(out):
                exec(
                    compile(
                        ast.Module(tree.body[: len(tree.body) - bool(last)], []),
                        slug,
                        "exec",
                    ),
                    space,
                )  # noqa: S102
                value = (
                    eval(compile(ast.Expression(last.value), slug, "eval"), space)
                    if last
                    else None
                )  # noqa: S307
            shown = out.getvalue() + (getattr(value, "data", None) or "")
            prose.append(f"\n[output]\n{shown}\n" if shown else "\n[cell]\n")
            end = cell.end()
        prose.append(fill(text[end:]))
    finally:
        os.chdir(here)
    if not quiet:
        print(f"\n{'=' * 20} {slug}\n" + "".join(prose))
    return space, "".join(prose)


def functions(slug: str) -> dict[str, str]:
    """Every function a post defines at the top level of a cell, without its docstring."""
    found = {}
    for cell in CELL.finditer(source(slug)):
        for node in ast.parse(cell[1]).body:
            if isinstance(node, ast.FunctionDef):
                if ast.get_docstring(node):
                    node.body = node.body[1:]
                found[node.name] = ast.unparse(node)
    return found


def landing_misses(space: dict) -> int:
    """How many rows of the landing page's table do not have Part 4's answer for world B."""
    page, misses = LANDING.read_text(), 0
    for name, estimator in space["ESTIMATORS"].items():
        answer = f"{estimator(*space['B']):.2f}"
        if not re.search(rf"^\| {name} \|.*\| {re.escape(answer)} \|$", page, re.M):
            misses += 1
            print(f"DIFFERS: {name} says {answer} in Part 4, not on the landing page")
    return misses


def main() -> None:
    parts = [int(a) for a in sys.argv[1:] if a.isdigit()] or range(1, 6)
    first, wrong = {}, 0
    for part in parts:
        space, _ = run(SLUGS[part - 1], quiet="--prose" not in sys.argv)
        print(f"part {part}: every cell and every inline number runs")
        if part == 4:
            misses = landing_misses(space)
            wrong += misses
            print(f"landing page: {misses} rows that differ from part 4")
    for slug in SLUGS:
        if not (ROOT / "posts" / slug / "index.qmd").exists():
            continue
        for name, code in functions(slug).items():
            home, original = first.setdefault(name, (slug, code))
            if code != original:
                wrong += 1
                print(f"DIFFERS: {name} in {slug} is not the one in {home}")
    print(f"{len(first)} functions compared, {wrong} differences in all")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
