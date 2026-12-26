---
paths:
  - "Makefile"
  - "_quarto.yml"
  - "/index.qmd"
  - ".gitignore"
  - ".github/workflows/**"
  - ".pre-commit-config.yaml"
  - "posts/*/media/**"
---

# Rendering: why the guards exist

`AGENTS.md` gives the commands. This file is the reasoning behind them, for when you
change the `Makefile`, CI, `.gitignore` or the site config, or a render misbehaves.

## What `make render` protects against

- **`QUARTO_PYTHON`.** The project render is
  `QUARTO_PYTHON="$(pwd)/.venv/bin/python" quarto render .`. Without it, Quarto
  resolves a Python that cannot see `--user`-registered kernelspecs and dies on the
  first post pinning a named kernel, after deleting `docs/`. Recover with
  `git checkout -- docs`.
- **Kernelspecs resolve while Quarto indexes the project**, before it consults
  `_freeze/`. A missing kernel fails the whole render, frozen output or not, which is
  why a fresh clone needs `make kernels-stub`.
- **A stale freeze fails early.** `make render` runs `make check-posts` first, so drift
  is reported with a message rather than after `docs/` is gone. It sends the log to
  `render.log`, echoes the tail and any error lines, and ends with `make docs-deleted`.

## The pinned Quarto

A newer Quarto rewrites the shared `docs/site_libs/` runtime, which broke older posts'
JavaScript once already (`452f1fe` restored it by hand). No check stops a PR that changes
`site_libs/`, so look for it in `git diff --stat`. The version is pinned in three places:
`QUARTO_VERSION` in the `Makefile`, the `check-quarto` guard on `make render` and
`make render-post`, and `QUARTO_VERSION` in `.github/workflows/ci.yml`, which is switched
off. This machine's system Quarto has been upgraded (1.10.20 as of 2026-11-11), so
`make quarto` installs 1.6.40 under `~/.local/share/quarto/1.6.40/`, beside it, and
every Makefile target then runs that copy; without it they refuse. For the rare command
that must call Quarto directly, `"$(make -s which-quarto)"` names the pinned binary.

## Expected and unexpected `site_libs/` changes

- The first post with `lightbox: true` (the When UMAP Lies series) added
  `docs/site_libs/quarto-contrib/glightbox/`; later lightbox posts should change nothing
  there.
- The first slide deck added `docs/site_libs/revealjs/` and three files under
  `docs/site_libs/quarto-html/`. reveal.js keeps its runtime under `revealjs/dist/`, and
  the Python packaging rule in `.gitignore` used to be an unanchored `dist/`, which
  swallowed it with no local warning, because your own render had written the files.
  The rule is now `/dist/`. `.gitignore` also ignores the copy every render writes to
  `_freeze/site_libs/revealjs/`, since nothing frozen depends on it.
- **A stale Sass cache changes generated file names.** Quarto caches Sass compiles per
  user (`~/Library/Caches/quarto/sass` on macOS), and a clean machine compiles from
  scratch. A cached compile once left the deck's syntax-highlighting variables out, so
  this machine named the stylesheet differently from CI, which still ran then, and CI
  reported the committed copy as deleted. If `docs-deleted` on another machine flags a
  `site_libs` file your own render keeps producing, move that cache aside, re-render, and
  commit what comes out.

## Three things `.gitignore` swallows

- **`data/` is ignored everywhere.** A post reading a data file at render time needs
  that path un-ignored (`posts.md`).
- **Training artefacts are ignored on purpose**: `checkpoints/`, `posts/**/results/`,
  and Quarto's `posts/**/index_files/` and `index_cache/`. The published copies live in
  `docs/` and `_freeze/`.
- **A render-time asset ignored at the source but tracked under `docs/` disappears on
  the next full render.** `posts/uses-of-tensor-factorizations/media/clip-cp.wav` and
  `clip-hosvd.mp4` are the live case: the post's code writes them, so the source copies
  are ignored, but the rendered copies are tracked. A project render deletes `docs/`,
  and because the post is freeze-backed its code does not re-execute, so the rebuilt
  `docs/` silently drops them and the page gets a dead `<video>`. `RENDER_KEEP` in the
  `Makefile` restores them, and the deletion check catches any new case.

## Site configuration

- `_quarto.yml` sets `output-dir: docs`, `site-url` (which makes the feed, the sitemap
  and the social cards absolute), `open-graph`/`twitter-card` (which read each post's
  `image:` and `description:`), navbar search, `draft-mode: unlinked`, and the site-wide
  link and scroll options. It also excludes `wt-*/` from the render.
- The home-page listing is configured in the root `index.qmd`, not `_quarto.yml`:
  `categories: true` builds the facet sidebar from every post's `categories:` (hence the
  closed vocabulary in `scripts/categories.txt`), and `feed: true` writes
  `docs/index.xml`. Quarto prints the facets in one alphabetical list, and
  `theme/category-groups.js` moves them into the groups of that file and makes the first
  name of a group find the whole group.
- **The listing globs only post entry files**, `/posts/*/index.qmd` and
  `/posts/*/index.ipynb`, plus the landing page of a series that takes one row
  (`posts.md`, "A series on the home page"). Listing the whole `posts` folder would put a deck, or any other
  page in a post's folder, on the home page as its own post. Keep the leading `/`:
  Quarto matches an unanchored listing glob at any depth, so `posts/*/index.qmd` also
  listed every post of a git worktree checked out inside the repo.
