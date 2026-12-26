# Going Bayesian: shared series files

| Path | What it is |
|---|---|
| `parts.yml` | Part order, titles, slugs and status |
| `index.qmd` | The landing page, which has the series' row on the home page: a Quarto listing of `parts.yml`, drawn by `../parts.ejs` |
| `python/requirements.txt` | The Python tools behind Parts 2 to 4 (PyStan, PyMC, NumPyro, Bambi), with versions |
| `python/requirements-images.txt` | PyTorch and friends, behind Part 5 |
| `R/environment.yml` | The R tools behind them (brms, rstanarm, glmnet, lme4), from conda-forge |

Navigation comes from `_extensions/series-nav/`: each post sets
`series-dir: ../../series/going-bayesian`.

## Where the code and the results are

- **The data, splits and scoring** belong to Part 1:
  `posts/does-going-bayesian-pay/src/bayespay/` and `data/`. Parts 2 and 3 import them, so
  Part 2, and Part 3's `new` question, score the held-out rows that Part 1 scored. Changing
  a file there means running the benchmarks of those three parts again.
- **Part 4 has its own data**: MovieLens 32M, a year of US flights and the Upworthy archive.
  Its `src/fetch_data.py` downloads about 1 GB into `data/`, which git ignores, checks the
  hashes and counts the rows. Only results are committed, since MovieLens has terms of its
  own.
- **Part 5 has its own data and scoring**: MNIST and Fashion-MNIST, 42 MB, which its
  `src/fetch_data.py` downloads and checks. Forecasts for every run land in `data/runs/`
  (ignored), and `src/collect.py` turns them into the committed tables.
- **A render runs no benchmark.** Each post reads its own committed `cache/`, on the light
  kernel `bayes-pays-blog`. The scripts in each post's `src/` write that cache, and Parts 2
  to 5 need the heavy environments listed here for it. `ENVIRONMENTS.md` has the
  recipe and the traps.
- **The code a post shows is the code that ran.** The posts print the lines of a script
  between `# [name]` and `# [end]`, less those after `# [quiet]` or `# [stage]`.
