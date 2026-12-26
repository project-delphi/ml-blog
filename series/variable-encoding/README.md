# Variable Encoding: shared series assets

| Path | What it is |
|---|---|
| `parts.yml` | Part order, titles, slugs and status |
| `index.qmd`, `parts.ejs` | The landing page: a Quarto listing of `parts.yml` |
| `references.bib` | The series bibliography; DOIs checked against Crossref |
| `python/vencoding/` | Data loaders, encoders, the PyTorch and boosted-tree trainers, metrics, the R bridge and report helpers |
| `python/vencoding/runs/` | The experiments: one module per experiment (a part may have two), each writing its results to `cache/` |
| `python/prepare_data.py` | Rebuilds the committed data files from the raw downloads |
| `data/` | The compact real-data files every post reads (provenance in its `README.md`) |
| `cache/` | Five-seed results the posts read; never written by a render |
| `widgets/vekit.js` | Drawing helpers shared by the parts' widgets (`VE`), on top of the site's widget kit |
| `R/environment.yml` | The conda-forge R environment the toolkit sections run |

Navigation comes from `_extensions/series-nav/`: each post sets
`series-dir: ../../series/variable-encoding`.

## How a part is built

1. **Run the experiment once.** `.venv-variable-encoding/bin/python -m vencoding.runs.<part>` trains every
   encoding × model × seed (seeds 0–4) and writes CSVs to `cache/`. Each run fits its
   encoders on the training rows of a stratified 60/20/20 split, so nothing about the
   validation or test rows leaks into the encoding.
2. **Write the widget data.** `.venv-variable-encoding/bin/python -m vencoding.runs.widgets` turns the cache into
   each post's `widget-data/data.js`.
3. **Render.** The post reads the cache and quotes its numbers inline. Only its
   toolkit section fits small models live, to show each library's code running,
   so a render needs the R environment and TensorFlow but never reruns an
   experiment. Quarto hashes `index.qmd` alone, so a rerun of
   either step needs an explicit re-render of the parts that read it.

The toolkit sections call R through `vencoding.rbridge`, which runs
`.renv-variable-encoding/bin/Rscript --vanilla` from `data/`. The environment and the
kernel recipe are in `ENVIRONMENTS.md`.
