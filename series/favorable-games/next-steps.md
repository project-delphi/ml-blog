# Favorable Games: what remains (plan of record, 2026-12-17)

Start here after a context reset. The history and every decision's reasoning are in
`progress.md` (decisions 1–15). The original design is in the plan file
`~/.claude/plans/swift-plotting-clock-of-395c51ed-e6c4-4a9a-a668-e0a873921d1e.md`.
House rules are in `AGENTS.md` and `STYLE.md`. This file lists what is left, in order, and
what is waiting on Ravi.

**Today only (2026-12-17):** Ravi demos on Zoom from 6 to 7pm. Until then, keep about 3% of
the token budget free: no reviewer agents, no long renders.

## 1. Where things stand

- **Branch `post/favorable-games` holds all the work, and nothing is committed.** HEAD is
  `2e132f7d` (main after PR #347).
  - **Main has moved on.** PR #348 merged the three-ways post on 2026-12-17 (`5b2ab0a4`;
    section 2). Some files this branch has untracked, or edited without committing, are
    now on main. Git refuses to merge over untracked files even when they are identical,
    and refuses over uncommitted edits to files the merge touches. So before merging
    main into this branch:
    - Remove the untracked copies that main now tracks:
      - `posts/gamblers-fortune-three-ways/` and its `_freeze/` and `docs/posts/` output;
      - `series/favorable-games/python/pyproject.toml`;
      - `favgames/{__init__,paths,plot,rbridge,report}.py`;
      - `R/environment.yml` and `R/install.R`.

      They matched main's copies at merge time; check each with `git diff --no-index`
      before removing it.
    - Reconcile `Makefile` and `scripts/cover_sources.yml`. Main already has the
      `favorable-games-blog` kernel and the three-ways cover entry.
    - Take main's generated `docs/` files and re-render (memory: generated docs conflict
      on every branch).
  - Untracked:
    - `series/favorable-games/`
    - the four parts' folders under `posts/`
    - `posts/gamblers-fortune-three-ways/`
    - their `_freeze/` and `docs/` output, and `docs/series/favorable-games/`
  - Modified and tracked:
    - `.gitignore` (+14 carve-outs)
    - `Makefile` (kernel `favorable-games-blog` in `kernels-stub`)
    - `scripts/categories.txt` (+Favorable Games, +Finance)
    - `scripts/cover_sources.yml` (+8)
    - `widget-kit/stage.js` (+7/−3), the **shared** 3D stage, and its copy under `docs/`
    - `docs/index.html`, `listings.json`, `search.json`, `sitemap.xml`, all from
      single-post renders
  - `catboost_info/` at the repo root is a stray from a CatBoost spike. Delete it before any
    commit. An earlier `rm -rf` was denied, so ask.
- **Environments:**
  - `.venv-favorable-games`, with the kernel `favorable-games-blog`, renders every part and
    the three-ways post.
  - `.venv-favorable-games-pipeline` is a side venv with no kernel, for LightGBM, CatBoost,
    arch and yfinance.
  - `.renv-favorable-games` is the R environment, built with
    `CONDA_SUBDIR=osx-arm64 ~/miniconda3/bin/conda`.
- **Preview** is a static server on `docs/`: `cd docs && ../.venv/bin/python -m http.server 8000`.
  Then open `http://localhost:8000/posts/<slug>/`.

## 2. The standalone post: "The Distribution of a Gambler's Fortune, Three Ways"

`posts/gamblers-fortune-three-ways/` sits outside the series (decision 13). It uses the
series kernel, and Part 1 links to it.

**Merged to main on 2026-12-17 (PR #348), ahead of the series, at Ravi's request.** It
shipped as it stood: Register B, with the Kullback–Leibler sentence and the subtitle.

- **Changes for the merge:**
  - `draft: true` was removed.
  - The opening lost its link to Part 1, which is not on main. The removed text,
    after "about 24,000 times the start", was
    ` ([Favorable Games, Part 1](../favorable-games-wealthy-friend/))`. Restore it
    when Part 1 ships; that edit needs a re-render of the post.
- **Also added to main:**
  - the `favgames` modules the post imports: `plot`, `report`, `rbridge` and `paths`;
  - `pyproject.toml`, `R/environment.yml` and `R/install.R`;
  - a Favorable Games section in `ENVIRONMENTS.md`.
- **`md_table`'s docstring was corrected** in both copies. The code was already right:
  `floatfmt` needs number parsing on.

**State:**
- Nine numbered sections:
  1. Setup: a general bet, with p_k, o_k and f_k per toss.
  2. The best stake: the Kelly fraction (p o − 1)/(o − 1), and the best growth rate as a
     Kullback–Leibler divergence.
  3. The running example: the 60% coin at even money, f = 0.2, n = 500.
  4. Exact count.
  5. Simulation, with Python and R tabs.
  6. Normal approximation.
  7. Error bounds: Stein, Berry–Esseen and DKW.
  8. Bets that change from toss to toss: two bets in turn, with an exact count, a grid
     bracket, a simulation and the non-identical Berry–Esseen bound.
  9. In practice: a table of the chance of ending behind at n = 100, 500 and 1,000 by each
     way, then a recommendation for each.
- Notation follows decision 15.
- Checks:
  - `checks/three_ways_prose.py` passes 131/131.
  - It renders with `make render-post`.
  - Headless Chrome found 214 formulas with no errors, every cross-reference resolved,
    nothing overflowed and the console was clean.
  - codespell is clean.

**Done before the merge:** STYLE.md's three cross-artifact checks, done by reading the
post:
- Figure 1's legend against the sentences that point at it;
- section 9's bullets against its table;
- the headings read alone.

**Left over, now edits to a published post:**
1. **One student-review round.** It was skipped for the merge. Use a fresh reviewer with
   a hidden-key quiz, and cut rather than add (memory: student review loop).
2. **The nits from PR #348's review that were not fixed:**
   - The R tab's "0.0126 ± 0.0004" and the averages 1.87 × 10⁸ and 1.74 × 10⁸ are
     typed by hand. The checker asserts them.
   - The comments in `pyproject.toml`, `environment.yml` and `install.R` describe modules
     and R packages that main does not have yet.
   - `paths.py` works only under an editable install, which `ENVIRONMENTS.md` now says.
3. **Optional, ask first:**
   - an R tab for section 8's code;
   - a sentence on saddlepoint approximations for small chances. It is not in the post,
     and adding it would bring in a fourth method.

## 3. The series

### Numbering

Decision 11 inserted a new Part 2. Older notes, file names and the Phase status table in
`progress.md` still use the nine-part numbering in places:
- `checks/part4_prose.py` was the scratchpad's `check_part3_prose.py` and checks the
  martingales part.
- The widget checkers `widgets/check_part*.mjs` may also carry the old numbers. Read each
  docstring before trusting a name.

| # | Slug | State | Next |
|---|---|---|---|
| 1 | `favorable-games-wealthy-friend` | Drafted and rendered. 5 review rounds, quiz 13/13. Prose checker `checks/part1_prose.py` 134/134. `check_part1.mjs` 18,300/18,300. P_j renamed π_j (decision 15). About 6,400 words, over the 6,000 target. | Checkpoint B |
| 2 | `favorable-games-fractions` | Drafted. 3 review rounds at 8/7/7. `checks/part2_prose.py` prints the numbers for a side-by-side read. | Checkpoint B; two open items (below) |
| 3 | `favorable-games-fatou` | Drafted. 5 review rounds, plateau at 7. Prose checker 45,230/45,230 at the time; its script is not in `checks/`. | Checkpoint B |
| 4 | `favorable-games-martingales` | Drafted. Prose checker 7,259/7,259; run `checks/part4_prose.py <post> <breiman text> <mansuy text>`. | Checkpoint B |
| 5 | `-magnitude` | Designed in `notes/part5-design.md`. Its favkit functions match the reference numbers. No prose. | Write only on Ravi's go-ahead |
| 6 | `-race` | Not started. Needs the even-money value iteration, which is left over from Phase 1. | After Part 5 |
| 7 | `-sawtooth` | Not started. `dp.py` exists, and errata 7, 9 and 10 are confirmed by test. | After Part 6 |
| 8 | `-boosted-trees` | Not started. Needs the ELEC2 pipeline. | Phase 3 |
| 9 | `-sp500` | Not started. Needs the market pipeline. | Phase 3 |
| 10 | `-spy-leaps` | Not started. Needs the options pipeline. Seed note: `notes/part10-seed-cash-rule.md`. | Phase 3 |

Also in the series folder:
- the landing page `series/favorable-games/index.qmd`;
- the edition `series/favorable-games/edition/`, a modern Quarto transcription of Breiman
  (1961), still a draft. `notes/pdf-fidelity.md` maps its pages and lists the errata.

### Waiting on Ravi

1. **Checkpoint B: read Parts 1–4, the landing page and the edition.** Flags to raise:
   - Part 1 runs over its word target.
   - Part 3's heaviest stretch, from fact 3 through the two boxes, scored ease 6, and
     reviewers twice read its closer as a glitch.
   - Part 2's two open items:
     - the Market's cut c sits beside the c in f_c in the widget (my recommendation: leave
       it);
     - reviewers called the recap of Part 1's notation redundant (it stays, as the place
       where the scheme is laid out).
2. **Edition rights.** The NYPL renewal files show no renewal for the 1961 volume, so it is
   likely US public domain. Ravi confirms before the edition is un-drafted. The paper PDF
   stays git-ignored either way.
3. **The go-ahead for Part 5.**
4. **A work-in-progress commit on this branch.** It is recommended, because it protects a
   large uncommitted tree, and drafts stay out of the listing. Commit only when Ravi says
   so.

### Writing Parts 5–10

The concepts and widgets for each part are in the original plan's series map. Every part
gets the following:
- **Prose:**
  - Register A (decision 1): claim headings, a purpose sentence and an on-ramp.
  - A one-word-sentence closer, then References.
  - Every symbol defined at first use, with subscripts kept (decision 9).
  - `{{< series-nav top >}}` and `{{< series-nav bottom >}}`.
  - Errata in collapsed "A misprint in the 1961 printing" callouts.
- **Notation (decisions 9 and 15):**
  - Capital letters for random quantities, Greek for fixed ones; bar means an average,
    hat an estimate, star the best.
  - Breiman's odds: a winning dollar comes back as o dollars.
  - m_j is the chance the odds imply; π_j is the true chance that bet j wins.
  - δ_k is taken, so Part 8 should write ε for estimation error.
  - Parts 5 and 7 must not write entropy as H(·), because H_k is the toss.
  - Part 7's θ(a) is reserved.
- **Code:**
  - Widgets use favkit.js plus a node sweep that asserts every number the prose quotes,
    across the whole control grid.
  - R tabs run live in Parts 1–7.
  - A prose checker goes in `checks/`.
- **Review:** the student-review loop (at most 5 rounds), then STYLE.md's three
  cross-artifact checks.
- **Leftovers from Phase 1:**
  - the arena simulation (`sim.py`), needed by Part 5;
  - the even-money value iteration at two grid sizes, needed by Part 6.
- **Phase 3 pipelines** (Parts 8–10) follow the plan's data section:
  - Heavy dependencies go in the side venv.
  - Long runs go under `caffeinate -i -s`.
  - Raw Yahoo prices and raw option rows stay git-ignored.
  - Leakage asserts run in pytest.
  - **Checkpoint C:** Ravi previews Parts 8–10.

## 4. Shipping (when Ravi asks)

1. Delete `catboost_info/` (ask first).
2. Bring `progress.md`'s Phase status table to the ten-part numbering. Write the
   `series/favorable-games/README.md` that the plan called for; the folder has none.
3. Check that the shared `widget-kit/stage.js` change leaves the other 3D posts working.
4. Run `make check` (lint, spelling, tests, check-posts). Run pytest with
   `.venv-favorable-games/bin/python -m pytest series/favorable-games/python/tests -q`,
   then the node sweeps in `series/favorable-games/widgets/`.
5. Re-run every prose checker in `checks/`:
   `PYTHONPATH=series/favorable-games/python .venv-favorable-games/bin/python series/favorable-games/checks/<name>.py`.
6. Do the project render through the `render-verify` agent (`make render`). It needs exit
   0, a clean `docs/` deletion check, and no churn in `docs/site_libs/`. Drafts must be
   absent from the listing, search and sitemap.
7. Run `git diff --stat`, then
   `git diff -- . ':(exclude)docs' ':(exclude)_freeze'`.
8. Commit with `docs/` and `_freeze/` on the branch, then open a PR with a real description.
   - Review `series/favorable-games/python`, the widgets and scripts with
     `/code-review high`, and the prose with `/code-review low`.
   - **Merge only on Ravi's say-so.**
   - After the merge, stop this repo's preview servers, matched by working directory.

## 5. Tools that survive a reset

- `checks/` (copied out of the session scratchpad on 2026-12-17; paths are repo-relative):
  - `part1_prose.py` and `three_ways_prose.py` assert every hand-written number against
    the post's text.
  - `part2_prose.py` prints the numbers for a side-by-side read.
  - `part4_prose.py` takes three paths as arguments.
  - `cdp.mjs` drives headless Chrome:
    1. Start Chrome with
       `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --remote-debugging-port=9338 --user-data-dir=<tmp> about:blank &`.
    2. Run `node series/favorable-games/checks/cdp.mjs 9338 http://localhost:8000/posts/<slug>/ series/favorable-games/checks/steps-<name>.json`.
    3. Kill Chrome afterwards.
- The review transcripts and hidden quiz keys are still only in the session scratchpad,
  which a reboot clears. They are disposable: a new review round writes new ones.
