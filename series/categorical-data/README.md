# Statistics for Categorical Data: shared series assets

| Path | What it is |
|---|---|
| `parts.yml` | Part order, titles, slugs and status |
| `index.qmd`, `parts.ejs` | The landing page: a Quarto listing of `parts.yml` |
| `references.bib` | The series bibliography; every DOI checked (see its header) |
| `includes/_housing.qmd` | The data paragraph every part opens with |
| `data/housing.csv` | `MASS::housing` (MASS 7.3-66), written with `write.csv(housing, row.names = FALSE)`: 72 rows of counts, 1,681 tenants |

Navigation comes from `_extensions/series-nav/`: each post sets
`series-dir: ../../series/categorical-data`.

All four posts pin the kernel `categorical-blog` over `.venv-categorical`
(`ENVIRONMENTS.md` has the recipe) and read `data/housing.csv` by relative path.
Part 2 also uses the monthly sea temperatures that ship inside statsmodels
(`statsmodels.datasets.elnino`), for one example.
