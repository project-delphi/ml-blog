# AGENTS.md

Guidance for any coding agent working in this repository. This is the canonical file:
make changes here, not in `CLAUDE.md`, which only imports it.

## What this is

A personal ML/data blog ("Synthetic Musings") built with [Quarto](https://quarto.org/)
and published to GitHub Pages at https://project-delphi.github.io/ml-blog/. Each post is
a self-contained `.qmd` or `.ipynb` under `posts/<slug>/`; the rendered site lives in
`docs/` and is served from `main`. Posts are dependency-isolated: `pyproject.toml`
carries only dev/lint tooling, and each executing post gets its own `.venv-<slug>` plus
a named kernel.

The product here is prose. The tooling exists to get prose onto the web with its
numbers intact; it is not the point of the repo.

## Reading screens

Readers use this blog on laptops and desktop computers. Design and check posts,
charts and interactive controls at laptop and desktop sizes. Keep the controls and
the result they change visible together where practical. Mobile layouts and phone
testing are out of scope unless explicitly requested.

## Where the detail lives

- **`STYLE.md`** — the prose rules. Read it as the reading index at its top directs.
- **`ENVIRONMENTS.md`** — how to build a post's venv and kernel, and why each step.
- **`README.md`** — the reader-facing tour.
- **`.claude/rules/`** — one file per topic, each scoped to the files it governs.
  Claude Code loads a rule automatically when it reads or edits a matching file. Any
  other agent, or a task that needs a topic before opening such a file, reads it
  directly.

| Rule | Covers | Scoped to |
|---|---|---|
| `posts.md` | post tiers, legacy posts, `freeze-realign`, `check-posts`, data files, drafts, frontmatter | `posts/*/index.qmd` and `.ipynb`, `requirements.txt`, the check scripts |
| `covers.md` | choosing and fitting `cover.png` | covers, `scripts/make_cover.py`, `cover_sources.yml` |
| `widgets.md` | the widget kit, 3D scenes, older sidecars outside the freeze hash | `widgets.js`, `widget-data/`, `model.js`, `widget-kit/` |
| `slide-decks.md` | a post's reveal.js talk version | `slides.qmd`, `slides.scss` |
| `theme.md` | the light/dark token pair, per-post CSS | `theme/`, `post.css`, `_quarto.yml` |
| `rendering.md` | why the render guards exist, `site_libs/` history, `.gitignore` traps, site config | `Makefile`, `_quarto.yml`, root `index.qmd`, `.gitignore`, CI |
| `hooks.md` | the Bash hooks and their tests | `.claude/hooks/`, `.claude/settings.json` |
| `claude-code.md` | subagents, review effort, the `land` skill | every Claude session |

## Rules that break the site

- **Never commit to `main`.** Every change — new post, edit, one-line typo — goes:
  feature branch in its own worktree → commit → push → PR with a real description →
  review → merge.
- **A git worktree is the default for every change, however small.** Start in one without
  being asked, and never work in the main checkout. Several sessions run at once here, and
  a branch switch or a project render in a shared checkout tramples the others' work. See
  [Worktrees](#worktrees).
- **Never run `python`, `python3`, or `pip` bare.** That resolves to Homebrew's
  interpreter, not this repo's. Use `.venv/bin/python`, `.venv-<slug>/bin/python`, or
  `uv run --no-project`, including for throwaway one-liners and `-m http.server`. Plain
  `uv run` deletes and re-syncs `.venv` before it runs anything.
- **Commit the re-rendered `docs/` with the source that changed it.** The site is served
  from `docs/` on `main`, and nothing on GitHub renders it for you.
- **There is no CI on GitHub.** The owner switched the `ci` workflow off for good on
  2026-12-24. Don't wait for checks on a PR, and don't switch it back on. `make check` and
  `make render` on your final commit are the only checks there are, so run them before you
  merge. GitHub may still call `checks` and `render` required and missing: that is no
  reason to wait.
- **Never edit a freeze-backed post without re-rendering it.** Quarto keys frozen output
  on an md5 of `index.qmd`, so a one-word prose fix invalidates the record and the next
  project render tries to execute the post. Four legacy posts cannot execute at all.
- **Never render with the `quarto` on PATH.** Use the `make` targets, which run the
  pinned 1.6.40 and refuse any other version. A newer Quarto rewrites `docs/site_libs/`,
  which has broken older posts before: churn under `site_libs/` in your diff is a stop
  sign, not noise.
- **Never `pre-commit run --all-files`.** The repo carries years of lint debt, so that
  rewrites hundreds of unrelated files into your diff. The installed hooks run on staged
  files only, which is the safe scope.

The rules on `main` and on bare `python`/`pip` are enforced by `PreToolUse` hooks on `Bash` (`.claude/hooks/`).

## Worktrees

One branch, one worktree, placed **beside** the repo. A worktree inside the repo becomes
part of the main checkout's Quarto project and gets rendered with it.

```bash
# from the main checkout
git fetch origin
git worktree add --no-track -b <branch> ../ml-blog-wt-<name> origin/main
ln -s "$PWD/.venv" ../ml-blog-wt-<name>/.venv    # the make targets need it
```

- **Build a new post's `.venv-<slug>` in the main checkout** and symlink it into the
  worktree the same way. A kernel stores an absolute path, so a venv that lives in the
  worktree breaks its kernel when the worktree goes.
- **Don't run `make install`, `make kernels-stub` or `uv sync` in a worktree.** Through
  the symlink they prune the shared `.venv` and point it at the worktree.
- **Fetch and merge `origin/main` just before the last `make render`.** Every branch
  rewrites the home page, search index and sitemap under `docs/`, so a stale base means
  conflicts there. Settle those by rendering again, never by hand.
- **Leave other worktrees alone**: `git worktree list` shows them, and each may belong to
  a running session. Once your own branch has merged, `git worktree remove` it.

## Editing a post

1. **Find its tier.** Read its `jupyter:` field and check whether
   `_freeze/posts/<slug>/` exists. A freeze-backed post re-executes on any edit, so it
   needs its real venv (`ENVIRONMENTS.md`; the kernel name is usually not the slug). A
   prose-only edit can skip the venv with `make freeze-realign SLUG=<slug>`.
   `.claude/rules/posts.md` has the tiers and the legacy exceptions.
2. **Match the register it is already in.** `STYLE.md` owns this; do not convert a post
   between registers unless asked.
3. **Edit prose only.** Leave executable cell bodies, widgets, and freeze figures alone
   unless the change is about them. An older post's `widgets.js` sits outside the freeze
   hash and needs an explicit re-render (`.claude/rules/widgets.md`).
4. **Re-render with `make render`**, then read [Before you ship a post](#before-you-ship-a-post).
5. **Ship** on a branch with `docs/` in the same commit.

## Adding a post

Start in a [worktree](#worktrees).

1. `posts/<slug>/index.qmd` with the frontmatter in `.claude/rules/posts.md`; the body
   opens with `![Title](./cover.png)`. The byline is names only: no degree, affiliation,
   employer or job title, for the author or a co-author.
2. Write it to `STYLE.md` — Register B for a new technical post.
3. Add `cover.png` (`.claude/rules/covers.md`).
4. If it runs code, build its venv and kernel, commit `requirements.txt`, and add the
   kernel name to `kernels-stub` in the `Makefile` (`ENVIRONMENTS.md`).
5. If it reads a data file at render time, un-ignore that path in `.gitignore`
   (`.claude/rules/posts.md`).
6. Add any new category to its group in `scripts/categories.txt`, in the same commit.
7. **Finish with `make render`.** A single-document render writes only
   `docs/posts/<slug>/`, so the post is live at its own URL but missing from the home
   page and search, and `make check-posts` fails.

## Rendering and checks

| Command | What it does |
|---|---|
| `make render-post SLUG=<slug>` | renders one post; **always executes its code** (freeze is honoured only by a project render), so it needs the real venv; for iterating |
| `make render` | the project render: rebuilds `docs/`, re-executing only posts whose source changed; runs `check-posts` first and the `docs/` deletion check last; log in `render.log` |
| `make check` | lint, spelling, tests and `check-posts`: everything that does not need Quarto |
| `make check-posts` | kernels, `requirements.txt`, freeze drift, listing membership, categories |
| `make preview SLUG=<slug>` / `make serve` | live preview / a static server for `docs/` |

- On a fresh clone run `make quarto` and `make kernels-stub` before the first render.
- A render that dies partway may already have deleted `docs/`: `git checkout -- docs`.
- Run the check scripts through `make`; typing their interpreter yourself is denied.
- `make fmt` applies ruff's fixes. A real word `make spell` rejects goes in
  `.codespell-ignore`, one per line.
- A `pre-commit run` while HEAD is on `main` fails `no-commit-to-branch` whatever your
  files are.

**Preview.** Hand back the preview URL as a clickable link at the very end of the reply,
on its own line, after the summary and caveats. One link per reply.

**Once merged**, stop the preview servers this repo started, confirm nothing survives,
and say so. Run the loop from the worktree, before you remove it: it only sees servers
started under the current directory. Match on working directory: other Quarto projects on this machine run their
own previews, and a static server started as `cd docs && …` has no `docs` in its
command line.

```bash
for pid in $(pgrep -f 'quarto.*preview|http\.server'); do
  cwd=$(lsof -a -p "$pid" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')
  case "$cwd" in "$PWD"|"$PWD"/*) kill "$pid";; esac
done
```

That final reply ends with `https://project-delphi.github.io/ml-blog/posts/<slug>/`
instead, noting it 404s for a minute or two while Pages rebuilds.

## Context discipline

`docs/`, `_freeze/` and `docs/search.json` are large and machine-written, and the posts
most worth editing run to 15,000 words. None of the generated output needs to be read to
be checked.

- **Never `git diff` bare after a render.** `git diff --stat` first, then
  `git diff -- . ':(exclude)docs' ':(exclude)_freeze'` for the substance. Use that long
  form: the short `:!_freeze` fails with `Unimplemented pathspec magic '_'`.
- **Never open a file under `docs/`, `_freeze/`, or `index_files/`.** Ask the query
  script, which reads in chunks and caps its own output:

  ```bash
  .venv/bin/python scripts/docs_query.py post <slug>      # page + listing + search
  .venv/bin/python scripts/docs_query.py widget <slug>    # is the served bundle current
  .venv/bin/python scripts/docs_query.py -F count 'x' docs/posts/<slug>/index.html
  ```

- **Send render output to a log**, then read `tail -40` and
  `grep -inE 'error|not found|traceback'` of it.
- **Slice posts for targeted edits.** `grep -n` for the phrase, then read from that
  offset. Read a post whole when writing it, restructuring it, or doing the read below.

## Before you ship a post

Three defects live *between* artifacts, so every per-artifact check passes and only a
deliberate read catches them: a widget or figure that teaches the opposite of the
sentence pointing at it, a worked example that contradicts the conclusion, and a heading
that contradicts its own section. `STYLE.md` has the procedure for each.
