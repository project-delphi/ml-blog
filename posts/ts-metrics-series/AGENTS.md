# AGENTS.md: the forecast evaluation series

Notes for any coding agent working in `posts/ts-metrics-series/`. The repository's own
`AGENTS.md` and `STYLE.md` still apply: work in a worktree, use the pinned Quarto through
`make`, never run a bare `python`. This file adds what is particular to this folder.

## What is here

| Path | What it is |
|---|---|
| `index.qmd`, `part-01-….qmd` to `part-11-….qmd` | the guide and its eleven parts |
| `_metadata.yml` | author, execution settings, and the navigation every page shows |
| `src/ts_metrics_eval/` | the shared package: data, splits, baselines, models, metrics, diagnostics, aggregation, the experiments, the figures |
| `artifacts/` | what the experiments wrote: `partNN.json` for a page, `widgets/partNN.json` for its widget |
| `widgets/` | one module per part, plus `parts.js` (controls, number formats) and `metrics.js` (the metrics again, in JavaScript) |
| `figs/`, `cover.png` | the figure at the top of each page, drawn by `covers.py`; `cover.png` is Part 1's |
| `data/manifest.json` | address, size, hash and terms of every download |
| `data/raw/`, `data/cache/` | the downloads and the forecasts kept between runs; git ignores both, apart from the two small files that Parts 1 and 2 load |
| `tests/` | pytest; `tests/node/` runs widget code under Node; `tests/browser/` presses the widgets in headless Chrome |

## Build and verify

Run these from this folder. Each recipe names its interpreter.

```bash
make setup                      # the environment and its kernel, once, in the main checkout
make data                       # download what is missing, check every file against the manifest
make artifacts                  # run all eleven experiments; about 5 minutes with a warm cache
make artifacts PARTS="part05"   # or only some
make covers PARTS="part05"      # redraw the figure at the top of a page
make verify                     # lint, the tests, and the 1,000-word limit: no render needed
make render                     # render the twelve pages, one at a time
make browser                    # press every widget 200 times at random, light and dark
```

Before a change ships, from the root of the repository: `make check`, then `make render`.

What the tests cover:

- **Identities and hand-checked values** of every metric: MAE is twice the pinball loss
  at 0.5, MASE does not change with the unit of the series, the interval score is
  2/α times the sum of two pinball losses, CRPS is twice the pinball loss averaged
  over all levels.
- **Leaks.** `splits.assert_future_blind` changes the series after the origin and
  requires the forecast to stay put. The tests run it on the baselines and on the lag
  models, and on four leaky pipelines that it has to catch.
- **The numbers typed on each page** (`test_claims.py`): every number in a
  description, a Takeaway and a cover's description has to be one the page computes.
- **Each widget against its page** (`test_widgets.py`, needs Node 22.7 or newer): the
  JavaScript metrics against the Python ones, and each widget's functions on its own
  file against the page's numbers.
- **Stand-ins.** Four quick experiments run with no file and no network. Every page
  is read against results marked as built on stand-ins, with the gaps that a full run
  without data showed, and has to print its warning.

## How a number reaches a page

1. An experiment, `src/ts_metrics_eval/experiments/partNN.py`, fits the models and
   returns two payloads. The runner saves them under `artifacts/`.
2. The page reads `artifacts/partNN.json` and prints each number with an inline
   expression. The slow fits all happen in the experiments, so a render takes seconds.
   Parts 1 and 2 also run one short example each, shown to the reader, on
   `data/raw/airpassengers/` and `data/raw/lynx/`. Those two files are tracked; a page
   must load no other raw file, or a render on a fresh clone waits for a download.
3. The widget reads `artifacts/widgets/partNN.json` and computes what it shows.

## Traps

- **A changed artifact does not reach a page by itself.** Quarto keys stored output on
  the `.qmd` alone, so the project render keeps the old numbers. After `make artifacts`,
  run `make render` here: a single-page render always runs the page's code.
- **A number typed by hand does not follow the experiment.** The description, the
  Takeaway and the cover's description run no code. `test_claims.py` fails when one of
  them no longer matches; correct the sentence, never the test.
- **A page and its widget must show the same digits.** Files hold five significant
  digits. A widget that scores raw outcomes from its file (Parts 1, 5 and 8) gets eight,
  named in the experiment's `DIGITS`, and Parts 5 and 8 score the page's table on
  the arrays as the file holds them (`artifacts.stored`). Pages 7, 9 and 10 read the
  widget's file outright.
- **Numbers are rounded one way.** `report.num` and `show` in `parts.js` both round a
  tie away from zero. Python's `round` and an f-string do not: 60.25 becomes 60.2.
- **A cache key hashes source code.** `cache.signature` takes the source of each
  function or module it is given. Part 11 names the whole `metrics` module, so any edit
  to `metrics.py` recomputes its forecasts (17 s). Parts 6 and 7 name single functions;
  an edit to one of those costs minutes of model fits. The numbers must not move.
- **Without a download an experiment uses a made-up stand-in.** `TSM_OFFLINE=1` forbids
  downloading. The page then says so in a notice, and `meta.data` in the artifact records
  `"source": "synthetic"`. Do not commit artifacts built that way.
- **A page has to survive a stand-in.** A stand-in need not hold every number the real
  series gives: on Jena's, the ridge is never behind the seasonal naive. A page that
  indexes such a result stops the render. Print "undefined" there, and put
  `not real or` in front of an assertion about the real series (`report.real`).
- **A cell shows its last line only.** `report.notice(…)` is the last line of each
  page's first cell. With a `def` under it the warning is worked out and never shown.
- **The stock prices may not be passed on.** `data/raw/stocks/` stays out of git, and
  Part 11's artifacts hold returns of the whole portfolio only. `test_package.py` tries
  to get one stock's prices back from every array in them, with a straight line. Run it
  before the first push of any new array: a pushed file cannot be taken back.
- **An inline expression must not sit inside `$…$`.** Quarto escapes its decimal point.
- **`ruff --fix` deletes an import it thinks unused.** `covers.py` imports colours that
  only some figures use; that line carries `# noqa: E402, F401`.
- **Every page stays under 1,000 words** (`make words`). Cut a sentence before adding one.
