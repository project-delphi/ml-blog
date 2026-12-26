# Favorable Games: shared series assets

Eleven parts in 66 pages (`posts/favorable-games-*`) unpack Leo Breiman's paper *Optimal Gambling Systems
for Favorable Games* (1961) for a second-year computer science student. This folder holds
everything that the posts share.

| Path | What it is |
|---|---|
| `parts.yml` | Part order, titles, descriptions, slugs and status, and one answer per part |
| `more-posts.yml` | The five posts that belong to the series and are not parts of it |
| `index.qmd`, `parts.ejs` | The landing page: a Quarto listing of the two files, one row per part and one for the five posts. It is the series' only row on the home page |
| `cover.png` | The landing page's cover. `favgames.runs.series_cover` draws it from the coins of the lab |
| `references.bib` | The series bibliography |
| `python/favgames/` | The mathematics (`kelly`, `ride`, `race`, `dp`, `learners`), the data (`elec`, `sp500`, `leaps`), the figure style, the covers and the R bridge |
| `python/favgames/runs/` | The long computations. Each one writes its results to `cache/` and the numbers of a lab to `widgets/` |
| `python/tests/` | The tests of the package. They also check that no gambler in Parts 8 to 10 sees the future |
| `python/requirements-pipeline.txt` | Pinned packages for the runs of Parts 8 and 10 |
| `cache/` | Results that the posts read; never written by a render |
| `data/` | What the runs read. `yahoo/` and `options/` are ignored by git, because others own them |
| `widgets/favkit.js` | The models and the drawing helpers of the labs, on top of the site's widget kit |
| `widgets/check_partN.mjs` | Every claim that a post makes about its lab, tested over all settings of the lab |
| `widgets/nlab.js`, `nkit.js`, `check_nlab.mjs` | The labs that follow the number of tosses, one spec per page, and every number that a page quotes from them |
| `widgets/betgame.js`, `betkit.js`, `check_betgame.mjs` | The betting game that opens page 1.1. `checks/steps-betgame.json` plays it with real clicks |
| `widgets/ridelab.js`, `ridekit.js`, `check_ridelab.mjs` | The lab of page 1.5, which follows one game and shows how deep it falls |
| `widgets/distlab.js`, `distkit.js`, `check_distlab.mjs` | The lab of the variables page, which draws one random variable whole: every value with its chance |
| `count-the-heads/`, `widgets/headslab.js`, `headskit.js`, `check_headslab.mjs`, `checks/heads_page.py` | The page that tests the chance you stake by, its lab of a hundred games, every number of the page, and its Python block |
| `widgets/ticketgame.js`, `ticketkit.js`, `check_ticketgame.mjs` | The game of page 7.2: three tosses to the goal, with the stepping stones and the eight tickets. `checks/steps-ticketgame.json` plays it with real clicks |
| `checks/partN_prose.py` | Every number that a post writes by hand, computed again |
| `checks/reading_time.py` | The words that stand open on every page, and the page counts of the landing page's three routes |
| `checks/run_part.sh`, `run_all.sh`, `page_shots.sh` | All checks and the render of one part; the checks of all parts; a page in a real browser, with pictures |
| `R/` | The R environment, and the tests that R and Python agree |
| `edition/` | The paper itself, set anew for the screen. It is part of the series (Ravi, 2026-12-19): the landing page lists it, and Parts 1 and 10 link to it |
| `notes/` | The design of each part, and what was cut |
| `notebook.md` | State of the work, fixed vocabulary, lessons. **Start here** |
| `next-steps.md`, `progress.md` | What remains, and the log of decisions with their reasons |

Navigation comes from `_extensions/series-nav/`: each post sets
`series-dir: ../../series/favorable-games`.

## How a part is checked

```bash
series/favorable-games/checks/run_part.sh 6 favorable-games-race           # numbers, lab, spelling, lint, render
series/favorable-games/checks/run_part.sh 6 favorable-games-race norender  # the same without the render
SHOTS=/tmp/shots series/favorable-games/checks/page_shots.sh \
  series/favorable-games/checks/steps-part6.json http://localhost:8765/posts/favorable-games-race/
```

The numbers in the text are typed by hand. The numbers check computes every one of them
again, so the text can't drift away from the code unnoticed. The page check looks for broken
formulas, references and pictures, moves the controls of the lab, and takes pictures of the
tables and figures. `checks/run_all.sh` runs the numbers and the labs of all parts and the
tests of the package, without a render.

## Where the data come from

| Part | Run | Writes |
|---|---|---|
| 6 | `runs.race_best` | the fastest strategy of the race, on two grids |
| 8 | `runs.elec_bets` | 27,263 bets on the price of electricity (OpenML 151, licence "Public") |
| 9 | `runs.fetch_sp500`, then `runs.sp500_days` | the daily series of the S&P 500, and what the post says about it |
| 9 | `runs.sp500_starts` | the gamblers of page 9.7, started in every January since 1994; it reads only the daily series, so it downloads nothing |
| 9 | `runs.sp500_short_pasts` | how fast the stake grows that a program picks after only a few years, for page 9.3; it reads only the daily series as well |
| 10 | `runs.fetch_options`, then `runs.leaps_years` | 216 one-year options, and what became of them |

The run of Part 6 takes about 15 minutes and the one of Part 8 about 5. Part 10 downloads
632 MB first, and then takes a few seconds. A render needs none of these runs, because it
reads `cache/`. `ENVIRONMENTS.md` has the recipes for the environments.

Three things are not in git: the PDF of the paper, Yahoo's prices (their terms forbid it),
and the file with the option prices (nobody says where it comes from). The posts read only
series and results that are derived from them.
