# AGENTS.md

Guidance for any coding agent working in this repository. This is the canonical file —
**make changes here, not in `CLAUDE.md`**, which only points at this one.

## What this is

A personal ML/data blog ("Synthetic Musings") built with [Quarto](https://quarto.org/)
and published to GitHub Pages at https://project-delphi.github.io/ml-blog/. Each post is
a self-contained `.qmd` or `.ipynb` under `posts/<slug>/`; the rendered site lives in
`docs/` and is served from `main`.

The product here is prose. The tooling exists to get prose onto the web with its
numbers intact; it is not the point of the repo.

Three files carry the detail:

- **`STYLE.md`** — the prose rules. Read it as the reading index at its top directs:
  the whole file for a new or restructured post, register-scoped for an ordinary edit.
- **`ENVIRONMENTS.md`** — how to build a post's venv and kernel, and why each step.
- **`README.md`** — the reader-facing tour.

## Rules that break the site

- **Never commit to `main`.** Every change — new post, edit, one-line typo — goes:
  feature branch → commit → push → PR with a real description → review → merge.
- **Never run `python`, `python3`, or `pip` bare.** That resolves to Homebrew's
  interpreter, not this repo's. Use `.venv/bin/python`, `.venv-<slug>/bin/python`, or
  `uv run` — including for throwaway one-liners and `-m http.server`.
- **Commit the re-rendered `docs/` with the source that changed it.** The site is
  served from `docs/` on `main`, so a source-only commit drifts the published site from
  the repo. CI (`.github/workflows/ci.yml`) renders every PR from the committed
  `_freeze/` and reports how far the PR's `docs/` is from a fresh render, but it does
  not publish: the rendered output still has to be in the commit.
- **Never edit a freeze-backed post without re-rendering it.** Quarto keys frozen
  output on an md5 of `index.qmd`, so a one-word prose fix invalidates the record and
  the next project render tries to execute the post.
- **Never `pre-commit run --all-files`.** The repo carries years of lint debt, so that
  rewrites hundreds of unrelated files into your diff.

The first two are enforced by `PreToolUse` hooks on `Bash`
(`.claude/hooks/block-main-commit.sh`, `block-bare-python.sh`). Both match on raw
command text, so a heredoc that merely writes those words into a file is denied too —
use the Write tool for that. The sibling `test-block-*.sh` assert each hook's
allow/block matrix; run the matching one after touching a hook.

## Editing an existing post

1. **Find out what tier it is.** Read its `jupyter:` field and check whether
   `_freeze/posts/<slug>/` exists. Freeze-backed means any edit forces a re-execution,
   so you need that post's real venv before you touch it — `ENVIRONMENTS.md` has the
   recipe, and the kernel name is usually not the slug.
2. **Match the register it is already in.** `STYLE.md` owns this; do not convert a post
   between registers unless asked.
3. **Edit prose only.** Leave executable cell bodies, widgets, and freeze figures alone
   unless the change is about them.
4. **If you touched `widgets.js` or `widget-data/*.json`, force a re-render.** See
   [Widget sidecars are outside the freeze hash](#widgets-the-kit-and-the-older-sidecars-outside-the-freeze-hash).
5. **Re-render with the project render.** Editing the source changes its md5, so
   `freeze: auto` re-executes that one post and nothing else, and the same pass
   refreshes `search.json`, which any prose edit leaves stale. That re-execution needs
   the post's **real** `.venv-<slug>` — on a clone where `make kernels-stub` registered
   a dependency-free stub under that kernel name, the render fails with
   `ModuleNotFoundError` after deleting `docs/` (`ENVIRONMENTS.md`). Use the
   single-document render only while iterating. Then `make check-posts`, then read
   [Before you ship a post](#before-you-ship-a-post).
6. **Ship** on a branch with `docs/` in the same commit. The `land` skill (user-level,
   in `~/.claude/skills/`, not this repo) automates branch → commit → push → PR →
   review, **and merges to `main` itself** when the review reports no *important*
   finding — so use it when the change is meant to land. When the user asked only for
   a PR to look at, do the steps by hand, or point them at the built-in `/ship`, which
   opens the PR and watches it but never merges. Only the user can start `/ship`.

The four legacy posts (`LEGACY_NO_ENV` in `scripts/check_posts.py`) are the exception:
they cannot be re-rendered at all. See [Why `_freeze/` is committed](#why-_freeze-is-committed).

## Adding a new post

1. `posts/<slug>/index.qmd` with the frontmatter below; the body opens with
   `![Title](./cover.png)`.
2. Write it to `STYLE.md` — Register B for a new technical post.
3. Add `cover.png` (see [Covers](#covers)).
4. If it runs code, build its venv and kernel, commit `requirements.txt`, and add the
   kernel name to `kernels-stub` in the `Makefile` (`ENVIRONMENTS.md`).
5. If it reads a data file at render time, un-ignore that directory in `.gitignore`
   (both the directory and `/**`, copying an existing carve-out). The pre-commit
   hooks already skip every `posts/*/data/`, `posts/*/widget-data/` and
   `posts/*/cache/` (results a post's own scripts write) through the top-level
   `exclude` in `.pre-commit-config.yaml`, so the 500 kB cap and the whitespace fixers
   never touch them; nothing to add there. Because the cap does not apply under
   `cache/`, check sizes there yourself and keep each file to what the posts read.
   The exception is data whose terms forbid redistribution, such as Yahoo Finance
   prices (`comparing-stock-pair-clouds`, the Contrasting Clusters series): it stays
   ignored, the post ships from `_freeze/`, and any edit that re-executes it needs the
   post's fetch script run first, with that post's venv (`src/fetch_prices.py`;
   `.venv-contrasting-clusters/bin/python -m contrasting.data`).
6. **Finish with a project render.** A single-document render writes only
   `docs/posts/<slug>/`, so the post goes live at its own URL while staying invisible on
   the home page and in search. `make check-posts` fails when a post is missing from
   `docs/listings.json`.

**Drafts.** `_quarto.yml` sets `draft-mode: unlinked`, so a post with `draft: true`
still renders in full to `docs/posts/<slug>/`. Once merged, anyone with the URL can
read it. A project render keeps it out of the listing, `search.json`, the sitemap and
the feed. Whether a link *to* a draft survives depends on how it is written. Quarto
resolves a link against the project's inputs, and a draft input becomes plain text.
So `[Part 2](../<slug>/index.qmd)` is unwrapped everywhere except `quarto preview`.
A directory link, `[Part 2](../<slug>/)`, matches no input, so it stays live from any
page. The Stein's method series links between its parts that way. `scripts/check_posts.py`
recognises a draft only when the line reads exactly `draft: true`; a trailing comment
hides it from the checker, which then reports the post as missing from the listing.
Un-drafting needs a project render, which rebuilds the listing, search and feed.

## Rendering

**One post** — `make render-post SLUG=<slug>`, which is `quarto render
posts/<slug>/index.qmd` through the pinned Quarto (below). Narrow blast radius, but it
**always executes that post's code** (`freeze` is honoured only on a project render), so
it needs the post's real venv.

**The whole site** — `QUARTO_PYTHON="$(pwd)/.venv/bin/python" quarto render .`. Deletes
and rebuilds `docs/`, but *respects* `freeze: auto`: it re-executes only posts whose
source md5 changed.

- `QUARTO_PYTHON` is not optional. A bare `quarto render .` resolves a Python that
  cannot see `--user`-registered kernelspecs and dies on the first post pinning a named
  kernel — *after* deleting `docs/`. Recover with `git checkout -- docs`.
- **`make render` is that command** with the guards around it: it runs the pinned
  Quarto and refuses any other version, runs `make check-posts` first (a stale freeze fails there with a
  message, not after `docs/` is gone), sends the log to `render.log`, echoes the tail
  and any error lines, and ends with the deletion check. `make render-post SLUG=<slug>`
  is the single-document render. `make serve` is the static server for `docs/`.
- Kernelspecs resolve while Quarto *indexes* the project, before it consults `_freeze/`.
  A missing kernel fails the whole render, frozen output or not. On a fresh clone run
  `make kernels-stub` first.
- **Don't render with the `quarto` on PATH.** A newer Quarto rewrites the shared
  `docs/site_libs/` runtime, which broke older posts' JavaScript once already (`452f1fe`
  restored it by hand), and CI fails a PR that changes `site_libs/`. The version is
  pinned in three places: `QUARTO_VERSION` in the `Makefile`, the `check-quarto` guard on
  `make render` and `make render-post`, and `QUARTO_VERSION` in CI. This machine's system
  Quarto has been upgraded (1.10.20 as of 2026-11-11), so `make quarto` installs 1.6.40
  under `~/.local/share/quarto/1.6.40/`, beside it, and every Makefile target then runs
  that copy; without it they refuse. For the rare command that must call Quarto directly,
  `"$(make -s which-quarto)"` names the pinned binary. Churn under `site_libs/` in your
  diff is a stop sign, not noise.
- **After any full render**, run `make docs-deleted` and restore what it lists — see
  the third `.gitignore` trap below. `make render` runs it for you.

**Preview** — `make preview SLUG=<slug>`, or serve the built output with
`.venv/bin/python -m http.server 8000 --directory docs`. Hand back the preview URL as a
clickable link at the very end of the reply, on its own line, after the summary and
caveats. One link per reply.

**Once merged, kill every preview server**, confirm nothing survives, and say so:

```bash
pkill -f "quarto.*preview"
# Match static servers on cwd, not argv: `cd docs && python -m http.server` has
# no "docs" in its command line, and cwd-matching also spares other projects.
pgrep -f "http\.server" | while read -r pid; do
  cwd=$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')
  case "$cwd" in "$PWD"|"$PWD"/*) kill "$pid";; esac
done
```

That final reply ends with `https://project-delphi.github.io/ml-blog/posts/<slug>/`
instead, noting it 404s for a minute or two while Pages rebuilds.

## Checks and lint

`make check` runs everything that does not need Quarto, and each piece has its own
target:

| Target | Runs | Notes |
|---|---|---|
| `make lint` | `ruff check` + `ruff format --check` | read-only; `make fmt` applies both |
| `make spell` | `codespell` over `.qmd`/`.md` | allow-list in `.codespell-ignore`, one word per line |
| `make test` | `pytest` over `tests/` | the two scripts under `scripts/` are the only tested code |
| `make check-posts` | `scripts/check_posts.py` | see below |

`check-posts` verifies that a code post pins a dedicated kernel (not the shared
`python3`) and a `requirements.txt`, that every pinned kernel appears in
`make kernels-stub`, that no post's frozen output has drifted from its source, and that
every non-draft post appears in `docs/listings.json`, and that every post's
`categories:` comes from `scripts/categories.txt`, spelled as that file spells it.
The home page's facets are built from those strings, so the list is a closed
vocabulary: add the name to that file in the same commit that first uses it.
`make check-posts ARGS=--no-categories` skips that one check while you are mid-edit,
but `make render` does not take the flag, so the name has to be in the file before the
render — which is the point, since the render is what publishes the facet. Run it
**through `make`** — the recipe's bare
`python3` (shared with `make freeze-realign`) is kept deliberately because both scripts
are stdlib-only and must work on a clone with no `.venv`. Typing
`python3 scripts/check_posts.py` yourself is denied by the hook, which never sees the
interpreter inside a `make` recipe.

**A stale freeze after a prose-only edit** does not need the post's venv:
`make freeze-realign SLUG=<slug>` splices the new prose into the frozen record and
updates its hash, then the next `make render` reuses the stored cell outputs. It refuses
whenever an executable cell or an inline `{python}` / knitr `r` expression changed, or
when it cannot place the new prose exactly, and says why. Flags go through `ARGS`:
`make freeze-realign SLUG=<slug> ARGS=--check` reports the verdict without writing, and a
`LEGACY_NO_ENV` post needs `ARGS=--legacy` as well, because the splice is the only safe
way to touch one of those (a re-render is impossible), so run `--check` first and keep
the change to prose or frontmatter. Rewriting the hash by hand is **not** an
alternative: the record stores the whole document as markdown, so a hash-only realign
republishes the old prose under a valid-looking record.

The pre-commit hooks are installed into `.git/hooks/` (`.venv/bin/pre-commit install`
and `--hook-type commit-msg` on a fresh clone), so a commit runs ruff, codespell,
shellcheck on `.claude/hooks/`, and the whitespace fixers over the **staged** files only.
That is the only safe scope: never `pre-commit run --all-files`. `no-commit-to-branch`
is one of those hooks, so a `pre-commit run` while HEAD is on `main` reports a failure
that has nothing to do with your files.

## Token discipline

Context is the scarce resource here, and this repo's shape works against it: `docs/` is
109 MB across 524 files, `docs/search.json` is 1.9 MB, the largest `_freeze` records are
half a megabyte of JSON, and the posts most worth editing run to 15,000 words. Almost all
of that is machine-written, and none of it needs to be read to be checked.

- **Never `git diff` bare after a render.** `git diff --stat` first, then
  `git diff -- . ':(exclude)docs' ':(exclude)_freeze'` for the substance. On commit
  `010ee29` that is 175 KB against 13.7 KB — the same change, 92% less to read. Use the
  `:(exclude)` long form: the short `:!_freeze` spelling fails with
  `Unimplemented pathspec magic '_'` on the leading underscore.
- **Never open a file under `docs/`, `_freeze/`, or `index_files/`.** `.claude/settings.json`
  denies the Read tool on all three. Every question actually asked of them — did the widget
  bundle land, is the post in `search.json`, did the media survive the render — is a
  counting question, and `scripts/docs_query.py` answers those without returning any of
  the file: it reads in chunks, caps its own output, and truncates every excerpt.

  ```bash
  .venv/bin/python scripts/docs_query.py post <slug>      # page + listing + search
  .venv/bin/python scripts/docs_query.py widget <slug>    # is the served bundle current
  .venv/bin/python scripts/docs_query.py -F count 'x' docs/posts/<slug>/index.html
  ```

  Prefer it to a bare `grep`, which the permission layer often refuses on a file that
  size. Ask `docs-inspect` when a question needs more than one call.
- **Send render output to a log**, then read `tail -40` and
  `grep -inE 'error|not found|traceback'` of it. A 139-post project render emits thousands
  of lines and the useful part is the last screenful. `render-verify` does this and returns
  a verdict.
- **Slice posts for targeted edits.** `grep -n` for the phrase, then read from that offset.
  Read a post whole when writing it, restructuring it, or running the checks in
  [Before you ship a post](#before-you-ship-a-post) — those genuinely need all of it in one
  head — and not otherwise.
- **Match review effort to the diff.** `/code-review` with no level silently reuses the last
  level typed, so name one. A prose-only change gets `low`: the review recipe hunts
  correctness bugs and a `.qmd` prose diff has none to find. Reserve `high` and `ultra` for
  `posts/**/src/*.py`, `scripts/`, `widgets.js`, and `.claude/hooks/`. Don't run `/simplify`
  and `/code-review` over the same diff — the recipes overlap and you pay twice.

### When to delegate

Three subagents live in `.claude/agents/`. Each exists to absorb a large volume of output
and hand back a verdict, because a subagent's tool output never enters the calling session:

| Agent | Use it for |
|---|---|
| `render-verify` | the whole project render, the `docs/` deletion check, `make check-posts` |
| `docs-inspect` | any yes/no question about rendered output under `docs/` |
| `post-locate` | finding where something is said or configured across the 139 posts |

**Do not delegate the prose.** A fresh agent re-reads this file, `STYLE.md`, and the post
before it can write a sentence, then hands back a diff that has to be read and re-verified
anyway — strictly more expensive than editing in place. The three defects in
[Before you ship a post](#before-you-ship-a-post) live *between* artifacts and need the whole
post in one head, which is exactly what delegation gives away.

## Before you ship a post

Three defects live *between* artifacts, so every per-artifact check passes and only a
deliberate read catches them: a widget or figure that teaches the opposite of the
sentence pointing at it, a worked example that contradicts the conclusion, and a heading
that contradicts its own section. `STYLE.md` has the procedure for each.

## Architecture

Posts are dependency-isolated: `pyproject.toml` carries only dev/lint tooling, and each
executing post gets its own `.venv-<slug>` plus a named kernel. See `ENVIRONMENTS.md`.

### Why `_freeze/` is committed

`_freeze/` is **tracked**. Four posts predate the venv-per-post convention
(`LEGACY_NO_ENV` in `scripts/check_posts.py`): no pinned kernel, no pinned versions,
dependencies pinned to nothing. Their frozen record is the only reproducible copy of
what they compute, and it is what lets the CI render job build the site with no ML
dependencies installed.

**Editing a legacy post breaks it** — the md5 changes and the next project render tries
to execute a post that cannot execute. To touch one, build it a venv + kernel +
`requirements.txt` first and delete its `LEGACY_NO_ENV` entry. Shrink that set, never
grow it. `STYLE.md` therefore does not license a style rewrite of those five.

A second exemption, `STALE_FREEZE_OK`, covers posts whose frozen output is knowingly
stale but inert because they have no code cells; the checker cancels the exemption
automatically if code cells appear.

### Widgets: the kit, and the older sidecars outside the freeze hash

New widgets are built on `widget-kit/kit.js` (one global, `WK`; contract and a worked
example in `widget-kit/README.md`). Every post loads the kit through
`posts/_metadata.yml`; the post lists its `widgets.js` under `resources:` and loads it
with a `<script src>` in a `{=html}` block next to the mount div. That needs no Python
cell, so a prose-only post can carry a widget, and a change to `widgets.js` or the kit
is republished by any project render without re-executing anything. Colour is a token
name, never a hex value. `attention` is the first post on the kit.

A 3D widget adds `widget-kit/stage.js` (one global, `WKStage`: three.js from a pinned
CDN URL, loaded lazily, with a drag-to-orbit camera and token-coloured helpers) between
the kit and the post's own scripts. `collinearity` is the worked example: its numbers
live in `model.js`, apart from the drawing, and `node posts/collinearity/src/check_model.js`
prints every figure the prose quotes from a widget. Run that script after touching a
`model.js`, and keep every quoted number in a stat tile, since the scene is absent when
three.js does not load.

A shrinking set of older posts still print their `widgets.js` (and usually
`widget-data/*.json`) into an inline `<script>` from a Python cell:
`bayesian-bootstrap`, `statistical-jackknife`, `svd-rotate-stretch-rotate`,
`uses-of-tensor-factorizations`
(`aav-immune-response` loads its bundle as a resource but predates the kit).
**Re-derive the list** with `grep -l 'widgets.js").read_text()' posts/*/index.qmd`
rather than trusting those names: each migration PR shortens the set, so between
one merge and the next this sentence is behind by however many are in flight.
For those, Quarto hashes `index.qmd` **alone**, so editing the sidecar leaves
`_freeze/` valid and a project render keeps serving the old bundle with no warning:
**re-render that post explicitly** (its real venv) before committing. Do not delete
`_freeze/posts/<slug>/` instead: `check_freeze` returns clean when a non-legacy record
is simply absent, so `make check-posts` stays green while `docs/` still serves the old
bundle. Each remaining post moves to the kit in its own PR, which is also when it
gets its one re-execution.

A different mechanism handles browser-run Python exercises: the vendored
`_extensions/r-wasm/live/`, used only by `numpy-to-jax`, via `engine: jupyter`,
`format: live-html`, and a `pyodide:` package list. Don't reinvent it as a hand-rolled
widget, and don't edit the vendored extension.

### Slide decks

A post's talk version is `posts/<slug>/slides.qmd` with `format: revealjs`, published
beside it as `…/<slug>/slides.html` and linked from the post's opening.
`how-to-read-a-paper-in-the-age-of-ai` is the worked example. Five things are not
obvious:

- **The home listing takes only post entry files**: the root `index.qmd` lists
  `/posts/*/index.qmd` and `/posts/*/index.ipynb`, not the whole `posts` folder. Listing
  the folder would put a deck, or any other page in a post's folder, on the home page as
  its own post, in the feed and in the category facets. Keep the leading `/`: Quarto
  matches an unanchored listing glob at any depth, so `posts/*/index.qmd` also listed
  every post of a git worktree checked out inside the repo. `_quarto.yml` also excludes
  `wt-*/` from the render for the same reason.
- **`posts/_metadata.yml` reaches the deck.** Its `toc: true` inserts a contents slide,
  so a deck sets `toc: false`. Its kit.js include is wanted. A deck also sets
  `search: false` so the post stays the search hit.
- **The tokens come from the theme list.** A deck has no light/dark pair, so it picks
  one half: `[dark, ../../theme/dark.scss, ../../widget-kit/chrome.scss, slides.scss]`
  (or `default` with `light.scss`). `dark.scss` also sets reveal's own `$body-bg`,
  `$body-color` and `$link-color`, so the deck goes dark without naming a colour, and
  `slides.scss` styles against the tokens. Re-run the dataviz validator against the
  half you pick: a pair that separates on light can merge on dark.
- **`#` headings stack slides vertically.** A level-1 heading makes a section slide,
  and the slides under it become a vertical stack. Navigation stays linear, so
  presenting is unaffected, but `Reveal.slide(i)` no longer counts slides. A browser
  check should go to `Reveal.getIndices(Reveal.getSlides()[i])`.
- **Keyboard and swipe belong to Reveal.** A presenter's clicker sends arrow keys, which
  `WKStage` also binds on a focused canvas. A deck's scene removes the canvas `tabindex`
  once built and puts `data-prevent-swipe` on its mount, so a drag orbits and the next
  click still advances. Fragments, not buttons, step a scene: listen for Reveal's
  `fragmentshown`/`fragmenthidden`/`slidechanged` on `document` and read the slide's last
  visible `.fragment[data-pass]`.

`check_posts.py`, `render-post`, `freeze_realign.py` and `docs_query.py post` all look
only at `index.qmd`, so they don't check a deck. Render it with
`"$(make -s which-quarto)" render posts/<slug>/slides.qmd` while iterating, and step every slide in a
browser before shipping. A scene drawn from outside data reads a committed snapshot
written by a fetch script under `src/` (`graph-data.js`, from
`src/fetch_citation_graph.js`), and the slide quotes the snapshot's date. Re-fetching
changes the numbers, so re-run `src/check_model.js` afterwards and update any slide text
that quotes them.

The first post with `lightbox: true` (the When UMAP Lies series) added
`docs/site_libs/quarto-contrib/glightbox/` the same way; later lightbox posts should
change nothing there.

The first deck added `docs/site_libs/revealjs/` and three files under
`docs/site_libs/quarto-html/`. Later decks should change nothing under `site_libs/`.
reveal.js keeps its runtime under `revealjs/dist/`. The Python packaging rule in
`.gitignore` used to be an unanchored `dist/`, which swallowed it, and nothing warned
locally, because your own render had written the files. The rule is now `/dist/`.
`.gitignore` also ignores the copy every render writes to `_freeze/site_libs/revealjs/`,
since nothing frozen depends on it.

**A stale Quarto Sass cache changes generated file names.** Quarto caches Sass
compiles per user (`~/Library/Caches/quarto/sass` on macOS), and CI compiles from
scratch. A cached compile left the deck's syntax-highlighting variables out, so this
machine named the stylesheet differently from CI, and CI's render reported the committed
copy as deleted. If CI's `docs-deleted` flags a `site_libs` file that your own render
keeps producing, move that cache aside, re-render, and commit what comes out.

### Three things `.gitignore` swallows

- **`data/` is ignored everywhere.** A post reading a data file at render time needs
  that path un-ignored, or a clone cannot rebuild it. Three carve-outs exist —
  `volcano-plots`, `dataset-to-biological-signature`, `tensor-inverses-in-practice` —
  each un-ignoring the directory *and* `/**`, since git will not descend into an
  excluded directory to find a negated file inside it.
- **Training artefacts are ignored on purpose**: `checkpoints/`, `posts/**/results/`,
  and Quarto's `posts/**/index_files/` and `index_cache/`. The published copies live in
  `docs/` and `_freeze/`.
- **A render-time asset ignored at the source but tracked under `docs/` disappears on
  the next full render.** `posts/uses-of-tensor-factorizations/media/clip-cp.wav` and
  `clip-hosvd.mp4` are the live case: the post's code writes them, so the source copies
  are ignored, but the rendered copies are tracked. A project render deletes `docs/`,
  and because the post is freeze-backed its code does not re-execute — so the rebuilt
  `docs/` silently drops them and the published page gets a dead `<video>`. Nothing
  warns you, which is why the render step ends with a check for deletions.

## Frontmatter and covers

A skeleton, not a literal template — `toc` and `code-fold` vary, and Register B needs
`number-sections: true`:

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

### Theme and per-post styling

The site theme is a light/dark pair in `_quarto.yml`: `zephyr` plus `theme/light.scss`
or `theme/dark.scss`, plus `widget-kit/chrome.scss`. Both halves define the same
`--w-*` custom properties (ink, muted, rule, paper, surface, accent, and a categorical
series c1–c6) under different values, and the mermaid palette. Anything styled with
`var(--w-*)` follows the reader's toggle; anything with a hex value does not.

- **Never set `theme:` in a post's `html` format.** Quarto 1.6 cannot merge a
  document-level `theme:` with the project's light/dark pair: the render dies with
  `Path must be a string` on that post, after `docs/` is deleted. A slide deck's
  `revealjs` format is the one exception, since the pair doesn't apply to it (see
  [Slide decks](#slide-decks)). Per-post styling goes in a plain CSS file via
  `css: post.css`, written against the tokens. The eleven posts that carried a `theme:`
  from before the pair existed were converted with `make freeze-realign` (their
  `theme.scss` compiled to `post.css` with Quarto's bundled dart-sass,
  `/Applications/quarto/bin/tools/*/dart-sass/sass`).
- Figures and hand-rolled widgets that draw in fixed colours (the older `widgets.js`
  files, the aav diagrams) stay on a white or paper card in both schemes rather than
  being recoloured; `posts/aav-immune-response/post.css` is the worked example, and
  its header comment says which rules are fixed and why.

`.ipynb` posts embed the same YAML in a raw cell at the top. `posts/_metadata.yml`
applies `freeze: auto`, `title-block-banner: true`, `toc: true` and `toc-depth: 3` to
every post; `_quarto.yml` sets `output-dir: docs`, `site-url` (which is what makes the
feed, the sitemap and the social cards absolute), `open-graph`/`twitter-card` (which
read each post's `image:` and `description:`), navbar search, and the site-wide link
and scroll options. The home-page listing is configured in the root `index.qmd`, not
`_quarto.yml` — including `categories: true`, which builds the facet sidebar out of
every post's `categories:` and is why that vocabulary is a closed list, and
`feed: true`, which writes `docs/index.xml`.

### Covers

Every post gets a `./cover.png`. Choose its source in this order:

1. **If** the post writes `cover.png` during its own render — `poor-persons-bayesian`,
   `tensor-factorizations`, `uses-of-tensor-factorizations`, all marked `skip: true` in
   `scripts/cover_sources.yml` — leave that file alone.
2. **Else if** the post has an in-post raster — a committed plot or photo, or a freeze
   figure under `_freeze/posts/<slug>/index/figure-html/` — copy the figure carrying the
   post's **main claim**, not simply the first image in the folder.
3. **Else** find a [Wikimedia Commons](https://commons.wikimedia.org/) image whose
   `LicenseShortName` is public domain, CC0, CC BY, CC BY-SA, Apache, MIT, or BSD —
   never NC or ND, and never a hotlinked Google result. Record the Commons title, page
   URL, and licence in `./cover-source.txt`.
4. **Else** stop. Do **not** draw a purple title card, category pill, or logomark.

Fit it with the shared generator; do not paste a title overlay on top:

```bash
uv run --with pillow --with pyyaml python scripts/make_cover.py \
  posts/<slug> --source <repo-relative-path>       # or --commons "File:Some_image.jpg"
uv run --with pillow --with pyyaml python scripts/make_cover.py --all
```

The default fills 1200×630 and centre-crops, which suits a wide figure and decapitates a
portrait — pass `--fit contain` for those, and look at the result rather than trusting
one run. Record the choice in `scripts/cover_sources.yml` (`source:` / `commons:` /
`skip: true`, plus `fit:`) so `--all` reproduces it and a later single-post run does not
silently re-crop. Do not add a per-post `src/make_cover.py`, and do not edit a
freeze-backed `index.qmd` merely to repoint `image:`.
