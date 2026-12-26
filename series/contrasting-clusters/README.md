# Contrasting Clusters: shared series assets

Everything the sixteen posts share lives here, so the series can move to a microsite or
a book by copying this folder and the post folders, and remapping two files.

| Path | What it is |
|---|---|
| `parts.yml` | The one place part order, titles, slugs and status live |
| `index.qmd`, `parts.ejs` | The landing page: a Quarto listing of `parts.yml` |
| `references.bib` | The series bibliography; every entry verified (see the header) |
| `includes/` | Callouts and notes repeated across parts (`{{< include >}}`) |
| `python/contrasting/` | The companion package: loaders, plot theme, effect sizes, simulators, R bridge |
| `R/` | R scripts the bridge calls, and the R environment's recipe |
| `data/` | `penguins.csv` (committed); PBMC 3k, 20 Newsgroups, Yahoo prices and KDD Cup 1999 (downloaded, git-ignored) |

Navigation comes from the project shortcode `_extensions/series-nav/`: a post sets
`series-dir: ../../series/contrasting-clusters` and writes `{{< series-nav top >}}`,
`{{< series-nav bottom >}}`, and `{{< series-link N >}}` for a link to Part N. All
three read `parts.yml`, so no post hard-codes another's URL.

## Rules the posts follow

1. Code reaches data and helpers only through `import contrasting`, never by path.
2. Links between parts go through `series-link` / `series-nav`.
3. Every figure is drawn by code in the post, with `fig-alt`.
4. No time-bound phrases: "Part 3", not "my previous post".
5. A callout used in more than one part is an include file here.

## Environments

- Python: `.venv-contrasting-clusters`, kernel `contrasting-clusters-blog`, with this
  package installed editable (`ENVIRONMENTS.md` has the recipe).
- R: a conda environment at `.renv-contrasting-clusters` (R 4.5; the system R is
  too old for current CRAN). Recipe in `R/environment.yml` and `R/install.R`.
  `contrasting.paths.rscript()` finds it; `CONTRASTING_RSCRIPT` overrides.
- Data: `.venv-contrasting-clusters/bin/python -m contrasting.data` downloads and
  caches PBMC 3k (10x Genomics, via Scanpy), 20 Newsgroups (via scikit-learn), daily
  prices from Yahoo Finance's chart service (whose terms forbid redistribution, so
  `data/yahoo/` must never be committed), and every normal web and mail connection
  from the full KDD Cup 1999 data. The KDD load takes about four minutes and 6 GB of
  memory once, then reads a small Parquet cache.

Tests: `.venv-contrasting-clusters/bin/python -m pytest series/contrasting-clusters/python/tests -q`.
