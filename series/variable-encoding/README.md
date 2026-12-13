# Variable Encoding: shared series assets

| Path | What it is |
|---|---|
| `parts.yml` | Part order, titles, slugs and status |
| `index.qmd`, `parts.ejs` | The landing page: a Quarto listing of `parts.yml` |
| `references.bib` | The series bibliography; DOIs checked against Crossref |
| `python/vencoding/` | Shared data loaders, contrast matrices, encoders and benchmark |
| `python/prepare_data.py` | Rebuilds the committed CSVs from the raw downloads |
| `data/` | The compact real-data files every post reads |
| `cache/benchmark.csv` | The leakage-free encoding benchmark behind Part 10 |
| `R/` | Small R scripts run through `Rscript` and quoted by the posts |

Navigation comes from `_extensions/series-nav/`: each post sets
`series-dir: ../../series/variable-encoding`.

All ten posts pin the kernel `variable-encoding-blog` over
`.venv-variable-encoding`. The recipe is in `ENVIRONMENTS.md`:

```bash
uv venv .venv-variable-encoding --python 3.12
uv pip install --python .venv-variable-encoding/bin/python \
  numpy pandas scipy scikit-learn statsmodels matplotlib tabulate category_encoders \
  palmerpenguins openml pyarrow torch keras jax jaxlib \
  ipykernel jupyter nbclient nbformat pyyaml
uv pip install --python .venv-variable-encoding/bin/python -e series/variable-encoding/python
KERAS_BACKEND=jax .venv-variable-encoding/bin/python -m ipykernel install --user \
  --name variable-encoding-blog
.venv-variable-encoding/bin/python series/variable-encoding/python/prepare_data.py
.venv-variable-encoding/bin/python -m vencoding.bench
```
