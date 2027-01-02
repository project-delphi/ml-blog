# Model fit as features grow: the code behind the series

Six pages, one Python package and the results that connect them. The landing page is
`series/model-fit-scaling/index.qmd`.

| Path | What it holds |
|---|---|
| `00-overview.qmd` … `05-synthesis-playbook.qmd` | the pages |
| `src/fit_scaling/` | the package: metrics, fit criteria, models, splits, sweeps |
| `artifacts/sweeps/<data set>/*.parquet` | the results: one row per seed, size, model and split |
| `artifacts/explorer/<data set>.json` | the averages that the explorer reads |
| `artifacts/run.json` | which code, data and library versions made each result |
| `artifacts/schemas/` | JSON schemas for the three kinds of JSON file |
| `data/manifest.json` | address, size, hash and licence of every download |
| `widgets/` | the explorer, the metric lab and their shared parts |
| `figs/` | the covers, drawn from the results by `fit_scaling.covers` |
| `tests/` | unit tests, and checks of the stored results |
| `_quarto.yml`, `standalone/` | the stand-alone build of the pages |
| `_metadata.yml` | what the pages share in both builds |

## Run it

From this folder:

```bash
make setup         # Python 3.12, the pinned packages and the pages' Jupyter kernel
make data          # download the data and compare them with the manifest (42 MB)
make test render check-links
```

`make render` writes a stand-alone copy of the pages to `_site/`, from the stored results. To
try every step on small samples first, in about six minutes:

```bash
make smoke test render REPLACE=1
git restore artifacts            # bring the full results back
```

A smoke run takes the place of the full results, so it stops without `REPLACE=1`, and the pages
say at the top that their numbers mean nothing. For the real numbers:

```bash
make sweeps                          # everything
make sweeps DATASET="adult housing"  # or some of it
make status                          # what is there, and whether the code has moved on
make covers
```

An interrupted sweep carries on where it stopped. The published pages come from
`make render` in the root of the blog. That build stores the output of every page in
`_freeze/`, and new results do not mark it stale: delete `_freeze/posts/model-fit-scaling`
after a sweep.

## Rules behind the numbers

- **Train, dev, test.** Every model is fitted to 1,000 training rows. Five-fold
  cross-validation on them plays the part of a dev set: it chooses the number of features
  and recalibrates the forecasts. 4,000 other rows are the test set, and choose nothing.
- **Splits.** Scalers, principal components, penalties and feature choices see training rows
  only (`tests/test_leakage.py`). The order in which features enter comes from separate
  *ranking* rows. Monthly returns are only forecast from earlier months, with a gap as long
  as the outcome.
- **One currency.** Log loss, AIC, AICc, BIC, WAIC and PSIS-LOO are all in nats per row, so
  they share an axis.
- **Seeds.** Every random draw has a seed made from its name, so a piece computed twice
  comes out the same.
- **Provenance.** `run.json` holds a hash of the numerical code, and one of the recalibration
  that follows the sweeps. A test fails when the code changes and the results do not.

## Data

`make data` fetches all of it. None is committed: not every owner allows copies.

| Data set | Fetched from | Terms |
|---|---|---|
| MNIST (LeCun, Cortes and Burges 1998) | PyTorch's mirror | none stated by the source |
| Fashion-MNIST (Xiao, Rasul and Vollgraf 2017) | Zalando Research | MIT |
| Adult (Becker and Kohavi 1996) | UCI Machine Learning Repository | CC BY 4.0 |
| California Housing (Pace and Barry 1997) | the copy that scikit-learn uses | none stated by the source |
| Factors and 49 industries | Kenneth R. French Data Library | copyright Fama and French |
| Treasury, bill and corporate bond yields | FRED, St. Louis Fed | the bond yields are Moody's |

The stored results are scores, and averages over groups of rows. They hold no row numbers
and no dates, so no source can be rebuilt from them.

French and FRED revise their files. When a download no longer matches the manifest,
`make data` stops and says so. To take the new version, move `data/raw/finance` away and run
`python -m fit_scaling.data --accept finance`. The finance sweeps then have to run again.

## Add a data set

1. Add its files to `SOURCES` in `data.py`, and a function that turns them into arrays.
2. Say in `draws.py` which rows rank the features, which train and which test.
3. List its pieces in `experiments.py`, with a title.
4. Try it with `make smoke DATASET=<name>`, then run `make sweeps`. A change to `draws.py`
   marks every data set except the finance ones as out of date, so they all run again.
