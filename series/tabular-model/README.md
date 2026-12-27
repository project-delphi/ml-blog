# Inside a Tabular Foundation Model: shared series files

| Path | What it is |
|---|---|
| `parts.yml` | Part order, titles, slugs and status |
| `more-posts.yml` | The post that belongs to the series and is not one of its parts, `tabular-foundation-models` |
| `index.qmd` | The landing page, which has the series' row on the home page: the questions, the glossary, the reading list, and Quarto listings of `parts.yml` and `more-posts.yml` drawn by `../parts.ejs` |
| `hub.js` | The route selector of the landing page (50, 60 or 75 hours) |
| `reads.css` | The series' own rules for widgets and tables; each of the twelve parts links it under `format: html: css:` |
| `python/scm_lab.py` | The machine with a gauge and a lamp, the exact answer and the one-weight reader (Parts 3 to 5, 7 and 12). Needs nothing but Python |
| `python/tiny_lab.py` | Trains the miniature of Part 7 on invented tables and compares it with exact chances |
| `python/market_lab.py` | The dated rows, the small market reader and the simple models of Part 11 |
| `python/causilo_lab.py` | Runs the released Causilo 1.5 and TabICL: `trace`, `forecasts` and `shuffled` |
| `python/write_widget_data.py` | Turns the results into `widgets/data-*.js` |
| `python/requirements.txt` | The versions that produced the numbers |
| `cache/` | What the labs wrote: outcomes (0 or 1), forecasts and scores, and no prices |
| `data/` | The downloaded closes and the trained market reader. Ignored by Git, and not to be published |
| `widgets/model.js` | The arithmetic behind the widgets (global `RM`), free of drawing |
| `widgets/draw.js` | The drawing parts they share (global `RD`), on top of `widget-kit/kit.js` |
| `widgets/data-*.js` | Written by `write_widget_data.py`; one file per topic |
| `checks/` | Scripts that keep the code, the prose, the widgets and the pages in step |

Navigation comes from `_extensions/series-nav/`: each post sets
`series-dir: ../../series/tabular-model`.

The twelve parts run no code when they are rendered. Their Python is shown with its output beside it,
and `checks/fences.py` runs it and compares.

The tour in `more-posts.yml` is different. It runs its code in a kernel of its own (`ENVIRONMENTS.md`),
has a `post.css` of its own, and no script in `checks/` covers it. After an edit to its prose, run
`make freeze-realign SLUG=tabular-foundation-models` before the render.

## What to run after a change

```bash
PY=.venv-tabular-fm/bin/python
S=series/tabular-model
$PY $S/checks/fences.py [slug ...]     # every python fence prints what its post shows
$PY $S/checks/check_labs.py            # tests of the labs and the dates; writes expected.json
node $S/checks/check_model.mjs         # the widgets' arithmetic against expected.json, and the routes
$PY $S/checks/make_covers.py [part ...]    # the cover.png files, drawn from the same results
$S/checks/sync.sh                      # copies the widgets into docs/ without a render
bash $S/checks/browse.sh $S/checks/steps/part2.json posts/tabular-model-two-dates/ 1300 dark
```

`browse.sh` opens one rendered page in headless Chrome, presses its controls as listed in the
steps file, compares what the page then says, and audits it. `steps/hub.json` belongs to
`series/tabular-model/`. Run one page at a time.

Numbers that the prose quotes from a widget, a table or another part are typed by hand. The steps
files test many of them, and not all.

## Making the results again

The labs take their versions from `python/requirements.txt` (Python 3.12). In this order:

1. `market_lab.py` reads `data/market.csv` with the columns `date`, `SP500` and `VIXCLS`, 2017 to
   2025. Without the file it asks FRED for the two series. FRED keeps ten years of `SP500`, so
   the download comes up short from January 2027.
2. `tiny_lab.py`, about four minutes with all its tests.
3. `causilo_lab.py trace`, `forecasts` and `shuffled`. The first use downloads the released weights
   from Hugging Face. `forecasts` takes the longest. It keeps finished columns in
   `data/released-partial.csv` and goes on from there when it was stopped, so delete that file after
   changing a feature or a version.
4. `write_widget_data.py` also needs `data/spy.csv` and `data/call.csv`: daily closes of SPY and of
   the call SPY251219C00600000, downloaded by hand from ChartExchange.

## What may not be published

- **The price histories.** The index providers and ChartExchange do not allow it. The posts quote a
  handful of closes. A forecast can give a close away: the *VIX alone* model returned all 1,003 of them at
  six decimals, and all but one at four. So the three formulas (`FORMULAS` in `market_lab.py`) answer in
  whole percents, which puts a close within about half a point, and `check_labs.py` tries to get
  the closes back. `data-call.js` holds 115 pairs of rounded changes, sorted by size and without dates.
- **Causilo's weights.** They are licensed for research and evaluation, not for commercial use.
- **Anything sent to a hosted model.** Every forecast was made on a laptop.

## Choices that are easy to undo by accident

- **Rows are divided by the date on which the answer became known**, not by the date they were
  written. The row of 31 December 2021 belongs to 2022.
- **2024–25 is a comparison, not an untouched test.** We have looked at those years. No post may
  call them unseen.
- **The nudged cell of Part 10 is a return, not a move.** Causilo puts columns in an order of its
  own, so `causilo_lab.py` finds them by their values and stores their names.
- **A move in the place of the VIX reads as a very high VIX**, since the feature is
  ln(VIX/20): 0.7 stands for a VIX of 40.
- **The small market reader of Part 7 and the miniature of Part 7 are two networks**: 1,473 weights
  taught on real windows, and 14,305 weights taught on invented tables.
- **TabPFN was not run for the twelve parts.** The licence of its current version has to be accepted by a
  person first. The tour in `more-posts.yml` ran the open version 2.
