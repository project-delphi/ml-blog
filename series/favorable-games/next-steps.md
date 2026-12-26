# Favorable Games: what remains (plan of record, 2026-12-17)

Start here after a context reset. The history and every decision's reasoning are in
`progress.md` (decisions 1–18). The original design is in the plan file
`~/.claude/plans/swift-plotting-clock-of-395c51ed-e6c4-4a9a-a668-e0a873921d1e.md`.
House rules are in `AGENTS.md` and `STYLE.md`. This file lists what is left, in order, and
what is waiting on Ravi.

**Today only (2026-12-17):** Ravi demos on Zoom from 6 to 7pm. Until then, keep about 3% of
the token budget free: no reviewer agents, no long renders.

## 0. Now: the clarity pass (decision 18, 2026-12-18)

Ravi: "There are real clarity issues, remember the audience is a second year cs student at a
middle rank university. Some of the concepts have been rushed and are unclear. I think this
applies to the whole series." Then: "The concepts should be painstakingly clear."

This comes before Part 7. Rewrite Parts 1 to 6 and the landing page in reading order.

- **The reader** knows Python, sums, one calculus course and a first probability course.
  Explain or drop anything past that.
- **Each part** teaches two or three ideas, as `STYLE.md` says. Each idea gets a question in
  plain words, a tiny case worked in full, a picture or a table, the rule in words, the
  formula with every symbol named, and a check with numbers.
- **What a part does not need goes out of the main text:** Breiman's general game, theorem
  numbers, misprints and proofs move to collapsed boxes or to the part that uses them.
- **The test:** a reviewer who lists every term, symbol and step they were not given, and who
  solves new cases. Recall quizzes passed every draft that Ravi found unclear.
- Keep the notation (decisions 9 and 15), re-run each part's checkers, and commit per part.
- **Progress:** Part 1 is done, reviewed, and approved in style by Ravi ("looks decent, keep
  going in this style", 2026-12-18). Parts 2 to 10 and the landing page
  are done too, and the reviews are worked in.
  `notebook.md` has the live checklist, the commands and the facts for the next parts.

## 1. Where things stand

- **Branch `post/favorable-games` was fast-forwarded to main (`5b2ab0a4`, PR #348) on
  2026-12-17. The work is committed locally and not pushed:**
  - `aa134107` holds Parts 1–4 and the series folder. It also holds the draft edition, the
    shared `widget-kit/stage.js` change, the `.gitignore` carve-outs, the two categories and
    the cover entries.
  - The commits after it hold the other parts and the clarity pass, one part at a time.
  - **Nothing is left uncommitted.** The three-ways post's revision went to main on
    2026-12-18 (PR #349). Its two check files, `checks/steps-three-ways.json` and
    `checks/three_ways_prose.py`, and that thread's notes in this file followed on
    2026-12-26.
- **Environments:**
  - `.venv-favorable-games`, with the kernel `favorable-games-blog`, renders every part and
    the three-ways post.
  - `.venv-favorable-games-pipeline` is a side venv with no kernel, for the data of Parts 8 and
    10. `python/requirements-pipeline.txt` pins it.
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

**Revised and merged to main on 2026-12-18 (PR #349, merge commit `6400957b`).** Ravi asked
for the big-O of each method, which method to use when accuracy, speed or memory comes first,
and "Is there a clear winner for accuracy too, I can't tell."
- **What changed:** the old section 9 is now three sections: 9 Accuracy, 10 Time and memory,
  11 In practice. `tbl-accuracy`, `tbl-cost` and `tbl-priorities` replace `tbl-practice`. The
  grid's spacing is called eta.
- **Findings behind the text.** Two review rounds corrected earlier versions of these, so
  recompute before rewording:
  - The exact count is the most accurate wherever it applies. The other three have no fixed
    order.
  - Compare a simulation by its standard error, not by "closer". At 1,000 tosses the standard
    error of 100,000 gamblers is the larger error (12% against 9.1%), yet one simulation is
    the closer in 55% of runs.
  - Halving eta halves the bracket with many different bets. With two kinds of bet it can
    leave anything from none to nearly all of it.
  - In equal time, the grid's bound and a simulation's two standard errors are about level at
    the post's settings.
  - With the distribution function summing over the last count, four kinds of bet at 500
    tosses take 2 million terms (0.01 s) and five take 104 million (0.33 s).
  - The jumps explain almost all of the normal approximation's miss at 100 tosses, 73% at 500
    and 37% at 1,000.
- **Checks:** `three_ways_prose.py` passes 160/160. Headless Chrome: 289 formulas, no errors.
- **`tbl-cost` is timed at render, so re-render on a quiet machine.** Beside another job the
  grid took 4.7 s instead of about 2 s. Compare with the published values (grid 2.2 s,
  simulation 0.26 s) before keeping a re-render.
- **Quarto evaluates inline `{python}` expressions in document order,** between the cells. One
  that uses a name before the cell that defines it fails the render.

**State (at the merge):**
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
3. **The five nits from PR #349's last review:**
   - Section 11 quotes numbers for the 60% coin without naming it: 459, 7,589 and 134,816
     gamblers; 264, 254 and 280 tosses; and the bound as a share of the chance.
   - The last column of `tbl-accuracy` should say that it compares the standard error.
   - "0.00040 in @tbl-cost" is not in that table. It is half the bracket from section 8.
   - The "roughly proportional to eta" in `tbl-cost` holds for many different bets, but the
     row is measured on two.
   - The equal-time comparison times the one-bet simulation, not the two bets in turn.
4. **Optional, ask first:**
   - an R tab for section 8's code;
   - a sentence on saddlepoint approximations for small chances. It is not in the post,
     and adding it would bring in a fourth method.

## 3. The series

All ten parts are written, reviewed and committed as drafts. Ratings are the last reviewer's, for
clarity and ease, from *before* the fixes that the review led to. Checks: hand-written numbers in
the text, then claims about the lab.

| # | Slug | Last review | Numbers | Lab |
|---|---|---|--:|--:|
| 1 | `favorable-games-wealthy-friend` | 9/8, style approved by Ravi | 157 | 18,304 |
| 2 | `favorable-games-fractions` | 9/8 | 203 | 73 |
| 3 | `favorable-games-fatou` | 8/7 | 240 | 28,091 |
| 4 | `favorable-games-martingales` | 7/6 | 171 | 7,966 |
| 5 | `favorable-games-magnitude` | 7/7, third round | 480 | 439,437 |
| 6 | `favorable-games-race` | 7/6 | 265 | 15,250 |
| 7 | `favorable-games-sawtooth` | 8/7 | 553 | 67,411 |
| 8 | `favorable-games-boosted-trees` | 8/7, second round | 349 | 2,700 |
| 9 | `favorable-games-sp500` | 7/8 | 356 | 14,262 |
| 10 | `favorable-games-spy-leaps` | 7/8, third round | 551 | 10,976 |

Also in the series folder: the landing page `index.qmd`, the map `README.md`, and the edition
`edition/`, Breiman's paper of 1961 set anew for the screen, still a draft. `notes/pdf-fidelity.md`
maps its pages and lists the errata. The landing page lists the edition and the three-ways post below
the ten parts, and Parts 1 and 10 link to the edition (Ravi, 2026-12-19: it "should be in the series. As
well as the additional post being noted").

### Waiting on Ravi

1. **Checkpoints B and C: read the ten parts and the landing page.** Part 1's style is approved.
2. **The edition goes out with the series** (Ravi, 2026-12-19). Know what that means: the repository is
   public and a draft on this blog renders in full at its own address (`draft-mode: unlinked`), so the
   text of 1961 is public **from the push on**. The NYPL renewal files show no renewal for the volume, so
   it is likely US public domain; other countries can differ. The paper PDF stays git-ignored.
3. **Two defaults, in use until Ravi says otherwise:** the horse race opens Part 8, and proofs sit
   in closed boxes with a worked example in the open text.
4. **The word to push, open a PR, and merge.**

### The rules that every part follows

They hold for later edits too. The fixed vocabulary is in `notebook.md`.

- **Prose:** Register A (decision 1). Claim headings, an on-ramp, one new idea in each paragraph, a
  closer of one-word sentences, then References. Every symbol is defined at first use and keeps its
  subscripts (decision 9).
- **Notation (decisions 9 and 15):** capital letters for random quantities, Greek for fixed ones; a
  bar means an average, a hat an estimate, a star the best. Breiman's odds: a winning dollar comes
  back as o dollars. ε is the estimation error. Entropy is never H(·), because H_k is the toss.
- **Numbers:** every hand-written number is in `checks/partN_prose.py`, and every claim about a lab in
  `widgets/check_partN.mjs`. Sentences that compare, rank or advise get a test of their own.
- **Data:** raw Yahoo prices and raw option rows stay git-ignored. No gambler sees the future, and the
  tests check that.
- **Review:** one independent reviewer plays the reader, then STYLE.md's three cross-artifact checks.

## 4. Shipping (when Ravi asks)

Done ahead of time (2026-12-19): `README.md` is written, `ENVIRONMENTS.md` has the recipes, the pipeline
venv has pinned packages, and the status table in `progress.md` is up to date. The change to the shared
`widget-kit/stage.js` is safe for the other 3D posts: it adds an option that only Part 2 passes.

The whole-site render was rehearsed on two copies of the branch, with `main` merged in, once with the parts
as drafts and once published. Both took under three minutes and ended with exit 0. Nothing was deleted,
`docs/site_libs/` did not change, and no post was executed. As drafts the parts are in no listing. Published,
all ten are in the listing (Part 1 on top), the search, the sitemap and the feed.

0. Merge `origin/main` into the branch first. On 2026-12-19 it merged without a conflict on a copy. But git
   refuses the merge while this checkout holds uncommitted copies of files that the merge would change. The
   post, its `_freeze/` record and its page under `gamblers-fortune-three-ways` were byte for byte the ones on
   `main` (PR #349). They belong to another session, so ask Ravi before you discard them.
1. Run `make check` (lint, spelling, tests, check-posts) and
   `series/favorable-games/checks/run_all.sh` (every number, every lab, the tests of the package).
2. Do the project render through the `render-verify` agent (`make render`). It needs exit
   0, a clean `docs/` deletion check, and no churn in `docs/site_libs/`. Drafts must be
   absent from the listing, search and sitemap.
3. Run `git diff --stat`, then
   `git diff -- . ':(exclude)docs' ':(exclude)_freeze'`.
4. Commit with `docs/` and `_freeze/` on the branch, then open a PR with a real description.
   - Review `series/favorable-games/python`, the widgets and scripts with
     `/code-review high`, and the prose with `/code-review low`.
   - **Merge only on Ravi's say-so.** Say in the PR that the text of the 1961 paper goes public with it.
   - After the merge, stop this repo's preview servers, matched by working directory.
5. Un-drafting: delete the line `draft: true` in the ten posts, set `status: published` in `parts.yml`, run
   `make freeze-realign SLUG=<slug>` for each of the ten, and do another project render. On 2026-12-19 all ten
   records took the splice on a copy of the branch, so no code has to run again. Delete the line in
   `edition/index.qmd` too; it runs no code and has no freeze. The landing page has no
   draft flag: it goes live with the first merge. Part 1's link in the three-ways post comes back then
   (section 2).

## 5. Tools that survive a reset

All of them are in `checks/`, with the usage in their first lines.

- `run_part.sh <N> <slug>`: numbers, lab, spelling, lint and the render of one part. `run_all.sh`: the
  numbers and labs of all parts and the tests of the package, without a render.
- `page_shots.sh <steps> <url>`: opens a page in headless Chrome, looks for broken formulas, references
  and pictures, moves the lab, and takes pictures. `mk_steps.py <N>` writes the steps of a part.
- `prosecheck.py`: what the numbers checks are built on.
- `mk_review.py`: the folder and the brief for a reviewer who plays the reader (`review_brief.md`).
- `serve_docs.py <folder> <port>`: a static server that can take the fifty requests of one page.

The review reports are only in the session scratchpad, which a reboot clears. What they led to is in
the posts and in `progress.md`.
