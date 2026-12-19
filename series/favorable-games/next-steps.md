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
  going in this style", 2026-12-18). Parts 2 to 9 and the landing page are done too, and the reviews are worked in. Part 10 is written and in review.
  `notebook.md` has the live checklist, the commands and the facts for the next parts.

## 1. Where things stand

- **Branch `post/favorable-games` was fast-forwarded to main (`5b2ab0a4`, PR #348) on
  2026-12-17. The work is committed locally and not pushed:**
  - `aa134107` holds Parts 1–4 and the series folder. It also holds the draft edition, the
    shared `widget-kit/stage.js` change, the `.gitignore` carve-outs, the two categories and
    the cover entries.
  - The commit after it holds Part 5 (`progress.md` decision 16).
  - **Left uncommitted on purpose:**
    - The three-ways post's edits after its merge (section 2, "Edited after the merge"):
      its `index.qmd`, `_freeze/` and `docs/posts/` output, `checks/steps-three-ways.json`
      and `checks/three_ways_prose.py`. Ship them to main from a worktree (section 2),
      not on this branch.
    - That thread's notes in this file.
    - The root `docs/index.html`, `index.xml`, `search.json` and `sitemap.xml`, which
      single-post renders rewrite. The project render at ship time regenerates them.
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
| 5 | `-magnitude` | Written and rendered (decision 16). 5 review rounds, quiz 13/13, plateau at 7–8. `checks/part5_prose.py` 100/100; `widgets/check_part5.mjs` 6,057/6,057. About 5,700 words. | Checkpoint B |
| 6 | `-race` | Written and rendered (decision 17). 2 review rounds at 8/7/8. `checks/part6_prose.py` 167/167; `widgets/check_part6.mjs` 6,329/6,329. About 6,200 words. | Clarity pass, then Checkpoint B |
| 7 | `-sawtooth` | Not started. `dp.py` exists, and errata 7, 9 and 10 are confirmed by test. | After the clarity pass |
| 8 | `-boosted-trees` | Not started. Needs the ELEC2 pipeline. | Phase 3 |
| 9 | `-sp500` | Not started. Needs the market pipeline. | Phase 3 |
| 10 | `-spy-leaps` | Not started. Needs the options pipeline. Seed note: `notes/part10-seed-cash-rule.md`. | Phase 3 |

Also in the series folder:
- the landing page `series/favorable-games/index.qmd`;
- the edition `series/favorable-games/edition/`, a modern Quarto transcription of Breiman
  (1961), still a draft. `notes/pdf-fidelity.md` maps its pages and lists the errata.

### Waiting on Ravi

1. **Checkpoint B: read Parts 1–5, the landing page and the edition.** Flags to raise:
   - Part 1 runs over its word target.
   - Part 3's heaviest stretch, from fact 3 through the two boxes, scored ease 6, and
     reviewers twice read its closer as a glitch.
   - Part 2's two open items:
     - the Market's cut c sits beside the c in f_c in the widget (my recommendation: leave
       it);
     - reviewers called the recap of Part 1's notation redundant (it stays, as the place
       where the scheme is laid out).
   - Part 5 (decision 16):
     - its title changed to "When Shortfalls Add Up";
     - its proof half is the slowest read (ease about 5);
     - every reviewer read its closer as a glitch;
     - Corollary 1 is one footnote;
     - its h (a head count) clashes with Part 4's h (a node).
2. **Edition rights.** The NYPL renewal files show no renewal for the 1961 volume, so it is
   likely US public domain. Ravi confirms before the edition is un-drafted. The paper PDF
   stays git-ignored either way.
3. **The go-ahead for Part 5: taken.** Ravi's "let's follow through" (2026-12-17) was read
   as the go-ahead, and Part 5 is written. Overrule this if the message meant something else.
4. **The work-in-progress commits: made, on the same reading.** They are local, on this
   branch, and not pushed (section 1).

### Writing Parts 6–10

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
  - the arena simulation (`sim.py`), which Part 5 turned out not to need (decision 16);
  - the even-money value iteration at two grid sizes, needed by Part 6.
- **Phase 3 pipelines** (Parts 8–10) follow the plan's data section:
  - Heavy dependencies go in the side venv.
  - Long runs go under `caffeinate -i -s`.
  - Raw Yahoo prices and raw option rows stay git-ignored.
  - Leakage asserts run in pytest.
  - **Checkpoint C:** Ravi previews Parts 8–10.

## 4. Shipping (when Ravi asks)

1. `catboost_info/` is gone (deleted 2026-12-18, with Ravi's yes).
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
  - `part1_prose.py`, `part5_prose.py` and `three_ways_prose.py` assert every
    hand-written number against the post's text.
  - `part2_prose.py` prints the numbers for a side-by-side read.
  - `part4_prose.py` takes three paths as arguments.
  - `cdp.mjs` drives headless Chrome:
    1. Start Chrome with
       `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --remote-debugging-port=9338 --user-data-dir=<tmp> about:blank &`.
    2. Run `node series/favorable-games/checks/cdp.mjs 9338 http://localhost:8000/posts/<slug>/ series/favorable-games/checks/steps-<name>.json`.
    3. Kill Chrome afterwards. A headless Chrome kept for many runs once stopped running
       the page's OJS cells, with a clean console. A fresh `--user-data-dir` fixed it.
- The review transcripts and hidden quiz keys are still only in the session scratchpad,
  which a reboot clears. They are disposable: a new review round writes new ones.
