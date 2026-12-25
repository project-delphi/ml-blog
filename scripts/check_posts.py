#!/usr/bin/env python3
"""Guard the two invariants that keep this blog renderable off one laptop.

1. A post that executes code must pin a dedicated kernel and commit the
   versions behind it, so its environment can be rebuilt from the repo.
2. Every post's frozen output must match its current source, because a
   project render re-executes anything whose source hash has drifted --
   and for the legacy posts there is no environment left to execute in.
3. Every kernel a post pins must be registered by `make kernels-stub`.
   Quarto resolves kernelspecs while *indexing* the project, before it
   consults _freeze/, so one missing name fails the entire render on a
   fresh clone -- while passing silently on the laptop that happens to
   have the real kernel installed.
4. Every post must appear in docs/listings.json, which only a *project*
   render writes. A single-document render publishes the post's own page
   and never touches the site index, so the post is live at its URL and
   invisible from the home page. A series takes one row there, its landing
   page, and each of its parts must be linked from that page.

Invariant 2 is the one that actually bit: the cover-image commits edited
11 post sources without re-rendering, silently marking their frozen output
stale. Nothing noticed until a full render was attempted months later.
Invariant 4 bit the same way: claude-api-python-sdk shipped from a
single-document render and was missing from the listing for as long as
nobody scrolled looking for it.

Stdlib only, so it runs against any interpreter without installing anything.

Invariant 5: every post's and series landing page's `categories:` uses strings
from scripts/categories.txt, spelled as that file spells them, so that the home
page's category facets stay a closed vocabulary rather than 76 near-synonyms.
The file itself may not hold one name in two spellings, such as LLM and LLMs.
`--no-categories` skips it, for the window while a new name is being added.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
FREEZE = ROOT / "_freeze" / "posts"
SERIES = ROOT / "series"
DOCS_SERIES = ROOT / "docs" / "series"
LISTINGS = ROOT / "docs" / "listings.json"
MAKEFILE = ROOT / "Makefile"

# The kernel list inside the kernels-stub recipe: `@for k in a b \<newline> c; do`
STUB_LIST_RE = re.compile(r"for k in\s+(.*?);\s*do", re.S)

CELL_RE = re.compile(r"^```\{(\w+)\}\n(.*?)^```", re.S | re.M)
EVAL_FALSE_RE = re.compile(r"#\|\s*eval:\s*false")
KERNEL_RE = re.compile(r"^jupyter:\s*(\S+)", re.M)
DRAFT_RE = re.compile(r"^draft:\s*true\s*$", re.M)

# Languages that need a kernel and therefore an environment. Diagram blocks
# (mermaid, dot) are handled by Quarto's own filters -- langgraph-vs-llamaindex
# is all `eval: false` Python plus four mermaid diagrams, and needs no venv.
COMPUTE_LANGS = {"python", "r", "julia"}

# Posts predating the venv-per-post convention: no dedicated kernel, no
# requirements.txt, and dependencies (diffusers, setfit, peft, transformers)
# whose environments no longer exist anywhere. They are reproducible only
# through committed _freeze/. Grandfathered so this check is green today and
# fires only on NEW drift -- a checker that is red on arrival gets ignored.
#
# Shrink this list, never grow it: if you edit one of these posts, build it a
# venv + kernel + requirements.txt per AGENTS.md and delete its line. Editing
# the source invalidates its frozen output, so there is no third option.
LEGACY_NO_ENV = {
    "data-types",
    "features-importance-after-clustering",
    "poor-persons-bayesian",
    "post-with-code",
}

# Frozen output that is knowingly stale. Both are prose posts with no code
# cells at all, so a re-execution runs nothing and the staleness is inert.
STALE_FREEZE_OK = {"pinecone-vs-weaviate", "pyspark"}


def executes_code(text: str) -> bool:
    """Report whether the post has a cell Quarto would actually run."""
    cells = [b for lang, b in CELL_RE.findall(text) if lang in COMPUTE_LANGS]
    return any(not EVAL_FALSE_RE.search(c) for c in cells)


def check_environment(slug: str, text: str, post_dir: Path) -> list[str]:
    """Require a pinned kernel and committed versions for a code post."""
    if slug in LEGACY_NO_ENV:
        return []
    problems = []
    kernel = KERNEL_RE.search(text)
    if not kernel:
        problems.append(
            "executes code but declares no `jupyter:` kernel, so it resolves to "
            "system Python. Give it a .venv-<slug> and a named kernel (AGENTS.md).",
        )
    elif kernel.group(1) == "python3":
        problems.append(
            "pins the shared `python3` kernel rather than a dedicated one, so its "
            "dependencies are whatever happens to be installed.",
        )
    if not (post_dir / "requirements.txt").exists():
        problems.append(
            "executes code but has no requirements.txt, so a re-render on drifted "
            "dependencies silently changes published output. Freeze it with "
            "`uv pip freeze --python .venv-<slug>/bin/python > requirements.txt`.",
        )
    return problems


def check_freeze(slug: str, source: Path, executes: bool) -> list[str]:
    """Match frozen output against its source; drift means re-execution."""
    record = FREEZE / slug / source.stem / "execute-results" / "html.json"
    if not record.exists():
        # For a legacy post the frozen output is the *only* reproducible copy
        # of what it computes -- there is no environment left to regenerate it
        # from. Losing the record is the unrecoverable case, so say so loudly.
        if slug in LEGACY_NO_ENV:
            return [
                "has no _freeze/ record, and no environment to rebuild one from. "
                "Restore it from git history: a project render will otherwise try "
                "to execute this post and fail.",
            ]
        return []
    if slug in STALE_FREEZE_OK:
        # Exemption is honoured only while its premise holds. If code cells get
        # added later, the staleness stops being inert and must be reported.
        if executes:
            return [
                "is exempted in STALE_FREEZE_OK on the grounds that it has no code "
                "cells, but it now executes code. Re-render it and drop the exemption.",
            ]
        return []
    stored = json.loads(record.read_text())["hash"]
    actual = hashlib.md5(source.read_bytes()).hexdigest()
    if stored == actual:
        return []
    if source.stem != "index":
        return [
            f"frozen output is stale ({stored[:8]} != {actual[:8]}). "
            f"Re-render posts/{slug}/{source.name} with the series kernel."
        ]
    return [
        f"frozen output is stale ({stored[:8]} != {actual[:8]}): the source changed "
        "without a re-render, so a project render will try to re-execute this post. "
        f"If only prose changed, `make freeze-realign SLUG={slug}` splices the new "
        "prose into the record; otherwise re-render with the post's venv.",
    ]


CATEGORIES = ROOT / "scripts" / "categories.txt"
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---", re.S)
CATS_INLINE_RE = re.compile(r"^categories:[ \t]*\[(.*?)\][ \t]*$", re.M)
CATS_BLOCK_RE = re.compile(r"^categories:[ \t]*\n((?:[ \t]+-[ \t]+.*\n?)+)", re.M)


def is_draft(text: str) -> bool:
    """Report whether the *frontmatter* (not a YAML example in the body) says draft."""
    fm = FRONTMATTER_RE.match(text)
    return bool(fm and DRAFT_RE.search(fm.group(1)))


def notebook_frontmatter(path: Path) -> str:
    """Return a notebook's leading raw cell, which is where its YAML lives."""
    try:
        cells = json.loads(path.read_text(errors="ignore")).get("cells", [])
    except json.JSONDecodeError:
        return ""
    if cells and cells[0].get("cell_type") == "raw":
        return "".join(cells[0].get("source", []))
    return ""


def categories(text: str) -> list[str]:
    """Read the post's `categories:` list from its frontmatter, unquoted."""
    fm = FRONTMATTER_RE.match(text)
    if not fm:
        return []
    head = fm.group(1) + "\n"
    if m := CATS_INLINE_RE.search(head):
        raw = m.group(1).split(",")
    elif m := CATS_BLOCK_RE.search(head):
        raw = [line.split("-", 1)[1] for line in m.group(1).splitlines() if "-" in line]
    else:
        return []
    return [c.strip().strip("\"'") for c in raw if c.strip().strip("\"'")]


def canonical_categories() -> set[str]:
    """The allowed category strings, from scripts/categories.txt."""
    lines = CATEGORIES.read_text().splitlines()
    return {ln.strip() for ln in lines if ln.strip() and not ln.startswith("#")}


def name_key(name: str) -> str:
    """The name without case, spaces, hyphens or a plural s, to match spellings."""
    return re.sub(r"[\s_-]+", "", name.casefold()).removesuffix("s")


def check_vocabulary(canon: set[str]) -> list[str]:
    """Flag a category that categories.txt allows in more than one spelling."""
    spellings: dict[str, list[str]] = {}
    for name in sorted(canon):
        spellings.setdefault(name_key(name), []).append(f"`{name}`")
    return [
        f"allows one category in {len(names)} spellings: {', '.join(names)}. Keep one."
        for names in spellings.values()
        if len(names) > 1
    ]


def check_categories(cats: list[str], canon: set[str]) -> list[str]:
    """Flag categories that are missing or not spelled as categories.txt spells them."""
    if not cats:
        return ["has no categories."]
    by_key = {name_key(c): c for c in canon}
    problems = []
    for c in cats:
        if c in canon:
            continue
        hint = by_key.get(name_key(c))
        problems.append(
            f"category `{c}` is not in scripts/categories.txt"
            + (f"; use `{hint}`." if hint else ".")
        )
    return problems


PART_SLUG_RE = re.compile(r"^[ \t-]*slug:[ \t]*([\w-]+)", re.M)
POST_LINK_RE = re.compile(r"""href=["'](?:\.\./)+posts/([\w-]+)/""")


def series_slugs(name: str) -> set[str]:
    """The posts of a series that its *built* landing page links to.

    The series names them in its YAML lists: parts.yml, and more-posts.yml for a
    post that is no part. Both halves are needed. The lists alone would pass a
    part that was added without a project render, and the links alone would pass
    any post that the landing page happens to mention.
    """
    page = DOCS_SERIES / name / "index.html"
    if not page.exists():
        return set()
    named = {
        slug
        for listed in (SERIES / name).glob("*.yml")
        for slug in PART_SLUG_RE.findall(listed.read_text())
    }
    return named & set(POST_LINK_RE.findall(page.read_text()))


def listed_slugs() -> set[str] | None:
    """Read the slugs the built site actually lists, or None if unbuilt.

    A listing that holds a series' landing page counts for every part which
    that page links to.
    """
    if not LISTINGS.exists():
        # docs/ is tracked, so this file is normally present on every
        # clone. Guard anyway: a tree with docs/ deleted should get a
        # skipped check, not a crash from a checker it did not ask for.
        return None
    slugs = set()
    for listing in json.loads(LISTINGS.read_text()):
        for item in listing.get("items", []):
            parts = item.strip("/").split("/")
            if len(parts) >= 2 and parts[0] == "posts":
                if len(parts) == 3 and parts[2].startswith("part-"):
                    slugs.add(f"{parts[1]}/{parts[2]}")
                else:
                    slugs.add(parts[1])
            elif len(parts) >= 2 and parts[0] == "series":
                slugs |= series_slugs(parts[1])
    return slugs


def check_listed(slugs: list[str]) -> dict[str, list[str]]:
    """Require one listing per post, with named lessons linked from its index."""
    listed = listed_slugs()
    if listed is None:
        return {}
    failures = {}
    for slug in slugs:
        folder, _, page = slug.partition("/")
        if not page:
            if slug not in listed:
                failures[f"posts/{slug}/"] = [
                    "is missing from docs/listings.json and any listed series. "
                    "Run `make render` and commit docs/."
                ]
            continue
        directory = LISTINGS.parent / "posts" / folder
        index = directory / "index.html"
        prefix = re.escape(f"../../posts/{folder}/")
        link = rf"""href=["'](?:\./|{prefix})?{re.escape(page)}(?:#[^"']*)?["']"""
        if slug in listed:
            failures[f"posts/{slug}"] = [f"List only posts/{folder}/ on the home page."]
        elif (
            folder not in listed
            or not index.is_file()
            or not (directory / page).is_file()
            or not re.search(link, index.read_text())
        ):
            failures[f"posts/{slug}"] = [
                f"Link this lesson from posts/{folder}/index.qmd and run `make render`."
            ]
    return failures


def stubbed_kernels() -> set[str]:
    """Read the kernel names `make kernels-stub` registers."""
    match = STUB_LIST_RE.search(MAKEFILE.read_text())
    if not match:
        return set()
    return set(match.group(1).replace("\\", "").split())


def check_kernel_stubs(pinned: dict[str, str]) -> list[str]:
    """Require every pinned kernel to be one `make kernels-stub` registers."""
    stubbed = stubbed_kernels()
    if not stubbed:
        return ["could not parse the kernel list out of the kernels-stub recipe."]
    return [
        f"`{kernel}` is pinned by posts/{source} but is not in the "
        "kernels-stub list, so a fresh clone cannot render *any* page. Add it "
        "to the Makefile."
        for source, kernel in sorted(pinned.items())
        if kernel not in stubbed
    ]


def main(argv: list[str] | None = None) -> int:
    # The taxonomy is normalised, so the categories check runs by default.
    # `--no-categories` exists for the window while a new category is being
    # added: check a post before its name is in scripts/categories.txt.
    args = sys.argv[1:] if argv is None else argv
    with_categories = "--no-categories" not in args
    # `--no-listing` is for the step *before* a project render: a new post is
    # legitimately absent from docs/listings.json until that render writes it.
    with_listing = "--no-listing" not in args
    canon = canonical_categories() if with_categories else set()
    failures: dict[str, list[str]] = {}
    if problems := check_vocabulary(canon):
        failures["scripts/categories.txt"] = problems
    if with_categories:
        # A series' landing page is a home-page row, so its tags are facets too.
        for landing in sorted(SERIES.glob("*/index.qmd")):
            if problems := check_categories(categories(landing.read_text()), canon):
                failures[f"series/{landing.parent.name}/index.qmd"] = problems
    pinned: dict[str, str] = {}
    slugs: list[str] = []
    for notebook in sorted(POSTS.glob("*/index.ipynb")):
        if not notebook.with_suffix(".qmd").exists() and not is_draft(
            notebook_frontmatter(notebook)
        ):
            slugs.append(notebook.parent.name)
    # Named lessons share a listing and environment, with separate freeze records.
    sources = [*POSTS.glob("*/index.qmd"), *POSTS.glob("*-series/part-*.qmd")]
    for source in sorted(sources):
        post_dir = source.parent
        path = source.relative_to(POSTS)
        text = source.read_text(errors="ignore")
        # `draft-mode: unlinked` (_quarto.yml) renders a draft but keeps it
        # out of the listing on purpose, so a draft is not a missing post.
        if not is_draft(text):
            slugs.append(
                post_dir.name
                if source.stem == "index"
                else str(path.with_suffix(".html"))
            )
        executes = executes_code(text)
        kernel = KERNEL_RE.search(text)
        if kernel:
            pinned[str(path)] = kernel.group(1)
        problems = check_freeze(post_dir.name, source, executes)
        if executes:
            problems += check_environment(post_dir.name, text, post_dir)
        if with_categories:
            problems += check_categories(categories(text), canon)
        if problems:
            failures[f"posts/{path}"] = problems

    if with_listing:
        failures.update(check_listed(slugs))

    stub_problems = check_kernel_stubs(pinned)
    if stub_problems:
        failures["Makefile (kernels-stub)"] = stub_problems

    if not failures:
        print(f"check-posts: OK ({len(LEGACY_NO_ENV)} legacy posts grandfathered)")
        return 0

    for where, problems in failures.items():
        print(f"\n{where}")
        for p in problems:
            print(f"  - {p}")
    print(f"\ncheck-posts: {len(failures)} file(s) need attention")
    return 1


if __name__ == "__main__":
    sys.exit(main())
