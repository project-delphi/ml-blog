---
paths:
  - "posts/*/index.qmd"
  - "posts/*/index.ipynb"
  - "posts/*/requirements.txt"
  - "posts/_metadata.yml"
  - "scripts/check_posts.py"
  - "scripts/freeze_realign.py"
  - "scripts/categories.txt"
---

# Posts: tiers, freeze, checks, frontmatter

## Three tiers

What an edit costs depends on which kind of post it is. Read the `jupyter:` field and
check whether `_freeze/posts/<slug>/` exists.

- **No frozen record.** A project render rebuilds it without executing anything.
- **Freeze-backed.** It pins a kernel and has a frozen record. Any change to `index.qmd`
  changes its md5, so the next project render re-executes it, in its real
  `.venv-<slug>` (`ENVIRONMENTS.md`; the kernel name is usually not the slug). On a
  clone where `make kernels-stub` registered a dependency-free stub under that kernel
  name, the render fails with `ModuleNotFoundError` after deleting `docs/`.
- **Legacy** (`LEGACY_NO_ENV` in `scripts/check_posts.py`). Four posts predate the
  venv-per-post convention: no pinned kernel, no pinned versions. Their frozen record is
  the only reproducible copy of what they compute, so they cannot be re-rendered at all.
  To change one beyond prose, build it a venv + kernel + `requirements.txt` first and
  delete its `LEGACY_NO_ENV` entry. Shrink that set, never grow it.

`_freeze/` is tracked for the legacy posts, and because it lets a fresh clone render the
site with no ML dependencies installed. A second exemption, `STALE_FREEZE_OK`, covers
posts whose frozen output is knowingly stale but inert because they have no code cells;
the checker cancels it automatically if code cells appear.

## Prose-only edits to a frozen post

`make freeze-realign SLUG=<slug>` splices the new prose into the frozen record and
updates its hash, so the next `make render` reuses the stored cell outputs and the
post's venv is not needed. It refuses, and says why, when an executable cell or an
inline `{python}` / knitr `r` expression changed, or when it cannot place the new prose
exactly. Flags go through `ARGS`: `ARGS=--check` reports the verdict without writing.
A legacy post needs `ARGS=--legacy` as well, since the splice is the only safe way to
touch one: run `--check` first and keep the change to prose or frontmatter.

Never rewrite the hash by hand. The record stores the whole document as markdown, so a
hash-only realign republishes the old prose under a valid-looking record.

## What `make check-posts` enforces

- a code post pins a dedicated kernel (not the shared `python3`) and has a
  `requirements.txt`;
- every pinned kernel appears in `make kernels-stub`;
- no post's frozen output has drifted from its source;
- every non-draft post appears in `docs/listings.json`, or is a part of a series whose
  landing page appears there and links to it;
- the `categories:` of every post and series landing page come from
  `scripts/categories.txt`, spelled as that file spells them;
- no two names in that file differ only in case, a hyphen or a plural s, as `LLMs` and
  `LLM`, or `machine-learning` and `Machine Learning`, once did.

The home page's facets are built from those category strings, so the list is a closed
vocabulary: add a name to the file in the same commit that first uses it. The file also
sets the groups and the order of the tags at the side: a blank line starts a group, whose
first name is its general one. That name finds every post of its group by itself
(`theme/category-groups.js`), so give a post the narrowest tag that fits: `LLM` needs no
`AI` beside it.
`make check-posts ARGS=--no-categories` skips that one check mid-edit, but `make render`
does not take the flag, so the name has to be in the file before the render.

Run it through `make`. The recipe's bare `python3` (shared with `freeze-realign`) is
deliberate: both scripts are stdlib-only and must work on a clone with no `.venv`, and
the hook never sees an interpreter inside a `make` recipe. Typing
`python3 scripts/check_posts.py` yourself is denied.

## Data files

`data/` is ignored everywhere, so a post that reads a data file at render time needs
that path un-ignored, or a clone cannot rebuild it. Copy an existing carve-out
(`volcano-plots`, `dataset-to-biological-signature`, `tensor-inverses-in-practice`):
un-ignore the directory *and* `/**`, since git will not descend into an excluded
directory to find a negated file inside it.

The pre-commit hooks already skip every `posts/*/data/`, `posts/*/widget-data/` and
`posts/*/cache/` through the top-level `exclude` in `.pre-commit-config.yaml`, so
nothing needs adding there. The 500 kB cap therefore never applies under `cache/`
either: check sizes there yourself and keep each file to what the posts read.

Data whose terms forbid redistribution, such as Yahoo Finance prices
(`comparing-stock-pair-clouds`, the Contrasting Clusters series), stays ignored and the
post ships from `_freeze/`. Any edit that re-executes it needs the post's fetch script
run first, with that post's venv (`src/fetch_prices.py`;
`.venv-contrasting-clusters/bin/python -m contrasting.data`).

## Drafts

`_quarto.yml` sets `draft-mode: unlinked`, so a post with `draft: true` still renders in
full to `docs/posts/<slug>/`, and once merged anyone with the URL can read it. A project
render keeps it out of the listing, `search.json`, the sitemap and the feed.

- **Link to a draft with a directory link**, `[Part 2](../<slug>/)`. Quarto resolves a
  link against the project's inputs and turns a link to a draft input into plain text,
  so `[Part 2](../<slug>/index.qmd)` is unwrapped everywhere except `quarto preview`. A
  directory link matches no input, so it stays live. The Stein's method series links
  its parts this way.
- `check_posts.py` recognises a draft only when the line reads exactly `draft: true`. A
  trailing comment hides it, and the checker then reports the post as missing from the
  listing.
- Un-drafting needs a project render, which rebuilds the listing, search and feed.

## Frontmatter

A skeleton, not a literal template: `toc` and `code-fold` vary, and Register B needs
`number-sections: true`.

```yaml
title: "..."
subtitle: "..."           # optional
description: "..."        # optional; the listing-card text
author: "Ravi Kalia"
date: "YYYY-MM-DD"
categories: [Some, Categories]
image: "./cover.png"
tags: [some, tags]
jupyter: <kernel-name>    # only posts with {python} cells
format:
  html:
    toc: true
    code-fold: true
    number-sections: true # Register B
```

- **Never set `theme:` in a post's `html` format.** Quarto 1.6 cannot merge it with the
  project's light/dark pair, and the render dies with `Path must be a string` after
  `docs/` is deleted. Per-post styling goes in `css: post.css` (`theme.md`).
- `.ipynb` posts embed the same YAML in a raw cell at the top.
- `posts/_metadata.yml` applies `freeze: auto`, `title-block-banner: true`,
  `toc: true`, `toc-depth: 3` and the widget-kit include to every post.
- `image:` and `description:` feed the Open Graph and Twitter cards; `categories:` feeds
  the home-page facets.

## A series on the home page

**Every series takes one row**, its landing page `series/<name>/index.qmd`, and its parts
stay off the home page. They stay in search. (`posts/jepa-series/` and
`posts/world-models-series/` keep their parts as pages of one post.)

- **A part** needs `series-dir: ../../series/<name>`, in its front matter or in
  `posts/<slug>/_metadata.yml`, which is outside the freeze hash. The root `index.qmd`
  leaves out every post that has it. It also needs an entry in the series' `parts.yml` and a
  project render: `check-posts` wants a link to it on the built landing page.
- **A post that belongs to a series and is no part of it** gets the same `series-dir` and an
  entry in `more-posts.yml`, as in Favorable Games. In `parts.yml` it would change the
  "Part 1 of 11" that series-nav prints on every page.
- **A landing page** carries its own `date:`, `categories:` with `Series` first, `image:`,
  `description:` and `series-length: "N parts"`, which its row shows. For a new series, copy
  `series/steins-method/`; its `../parts.ejs` lists the parts.

Give every part of a series the same `date:`. `parts.yml` alone sets the order of the parts;
the `order:` that older parts carry placed them on the home page, and does nothing now.
