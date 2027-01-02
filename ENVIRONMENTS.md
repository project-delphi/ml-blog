# Post environments

How to build, rebuild, and reason about the per-post Python environments. `AGENTS.md`
has the short version; this file has the recipes and the reason each step is there.

Never install with a bare `pip` — that hits the system Python or fails outright on an
externally-managed one. Name the interpreter every time.

## Three tiers of post

`pyproject.toml` carries only dev/lint tooling. No numpy, sklearn, or torch.

1. **Executes at render** — its own gitignored `.venv-<slug>`, a named Jupyter kernel,
   `jupyter: <kernel-name>` in the frontmatter, and a committed
   `posts/<slug>/requirements.txt`. Count them with `ls posts/*/requirements.txt`.
   Venv and kernel names are historical abbreviations and often do **not** match the
   slug (`convex-optimization-interior-point-methods` → `.venv-ipm` / `ipm-blog`;
   `sir-training-vs-calibration` → `.venv-sir` / `sir-blog`). Read the post's
   `jupyter:` field rather than guessing.
2. **Displays code only** — every cell `#| eval: false`, pinning `blog-base`, a shared
   kernel over the base `.venv` (`make install && make kernel`). The Claude-API posts
   are these. Quarto still needs *some* working kernel to structurally process
   `{python}` cells even when nothing runs. Mermaid and other diagram blocks go
   through Quarto's own filters and need no kernel.
3. **Assets built ahead of the render** — a `posts/<slug>/src/` of scripts you run
   yourself, output committed. See the last section.

`.ipynb` posts are never executed by Quarto; their stored cell outputs are used as-is,
which is why none of them have a `_freeze/` record.

## Building a post venv

```bash
# in the main checkout, so that the kernel outlives the worktree
uv venv .venv-<slug>
uv pip install --python .venv-<slug>/bin/python <post deps> ipykernel jupyter nbclient nbformat pyyaml
.venv-<slug>/bin/python -m ipykernel install --user --name <kernel-name>
ln -s "$PWD/.venv-<slug>" ../ml-blog-wt-<name>/.venv-<slug>

# in the worktree, where the post is
QUARTO_PYTHON="$(pwd)/.venv-<slug>/bin/python" "$(make -s which-quarto)" render posts/<slug>/index.qmd
uv pip freeze --python .venv-<slug>/bin/python > posts/<slug>/requirements.txt
```

Every line fixes a real failure:

- `"$(make -s which-quarto)"` is the pinned Quarto 1.6.40 that `make quarto` installs. The
  `quarto` on PATH may be newer, and a newer one rewrites `docs/site_libs/`.

- `ipykernel` alone is not enough. Without Quarto's execution stack (`jupyter
  nbclient nbformat pyyaml`) a render dies with `ModuleNotFoundError: No module named
  'yaml'` from Quarto's `jupyter.py` shim.
- Without `QUARTO_PYTHON`, `quarto render` resolves a Python that cannot see a
  `--user`-registered kernel and fails with `Jupyter kernel '<name>' not found. Known
  kernels: python3`.
- The freeze is not optional. `requirements.txt` is what lets a re-render be checked
  against the versions that produced the published output.

**Also add the new kernel name to `kernels-stub` in the `Makefile`.** A name missing
there fails a project render on any fresh clone, since kernelspecs resolve before
`_freeze/` is consulted. `make check-posts` enforces this.

If a render picks up the wrong environment, `jupyter kernelspec list` and the kernel's
`argv[0]` say which interpreter it actually resolved to.

Venvs predating uv still work, driven by `.venv-<slug>/bin/python -m pip` (a `uv venv`
has no `pip`). Recreate one in place from its lockfile to migrate — kernel specs store
an absolute path, so reusing the directory name keeps the registration valid.

## The Hugging Face posts share two venvs, not thirteen

Thirteen posts (`datasets`, `hub`, `tokenizers`, `peft`, `transformers-library`,
`hugging-face-evaluate-library`, `optimum`, `setfit`, `diffusers`,
`classifying_text_chunks`, `langchain`, `evaluation-metrics`, `soft-vs-hard-prompts`)
share ~90% of their dependency closure, most of it `torch`. Each venv is ~1.2 GB and
`uv` copies rather than hardlinks here, so thirteen would be ~15 GB of near-identical
wheels. They pin one of two shared kernels:

- **`huggingface-blog`** over `.venv-huggingface` — `transformers` 5.x. Eleven posts.
- **`huggingface-t4-blog`** over `.venv-huggingface-t4` — `transformers` 4.57.x. Two
  posts, `optimum` and `setfit`, only because those packages cap it. `optimum-onnx`
  declares `transformers<4.58.0`; `setfit` declares no upper bound but imports
  `transformers.training_args.default_logdir`, which 5.x removed — so it *resolves*
  against 5.x and then fails at import. A resolver-only check misses that: import the
  packages before trusting a resolve.

`requirements.txt` records a freeze, not intent, so the package sets live here:

```bash
uv venv .venv-huggingface --python 3.12
uv pip install --python .venv-huggingface/bin/python \
  torch transformers datasets tokenizers huggingface_hub evaluate peft \
  sentence-transformers diffusers accelerate safetensors \
  rouge_score sacrebleu nltk absl-py bert_score scikit-learn numpy pandas matplotlib Pillow \
  torchvision opencv-python-headless \
  pypdf langchain langchain-core langchain-text-splitters langchain-huggingface \
  ipykernel jupyter nbclient nbformat pyyaml
.venv-huggingface/bin/python -m ipykernel install --user --name huggingface-blog

uv venv .venv-huggingface-t4 --python 3.12
uv pip install --python .venv-huggingface-t4/bin/python \
  "optimum-onnx[onnxruntime]" setfit transformers torch datasets evaluate \
  sentence-transformers scikit-learn sentencepiece \
  ipykernel jupyter nbclient nbformat pyyaml
.venv-huggingface-t4/bin/python -m ipykernel install --user --name huggingface-t4-blog
```

`setfit` is deliberately absent from the first set: it resolves fine there and then
breaks the kernel at import.

The trade: for these thirteen, `requirements.txt` is a copy of a shared freeze, so
bumping a dependency for one post changes the versions recorded for every post on that
kernel. `_freeze/` hashes source only, so nothing silently re-executes — but committed
versions and the versions that produced a post's output can drift apart.
**Re-render every post on a kernel when you bump that kernel's venv.**

## The Calibrated Decisions posts share one venv

`calibration-and-proper-scoring-rules` and `recalibration-and-decisions`, Parts 2 and 3
of one series, pin the kernel **`calibration-blog`** over `.venv-calibration`. They run
the same generating process on the same small stack, so one venv serves both; each post
still commits its own copy of the freeze. Part 1, `jev-system-one-model`, runs no code.

```bash
uv venv .venv-calibration --python 3.12
uv pip install --python .venv-calibration/bin/python \
  numpy pandas scipy matplotlib scikit-learn statsmodels tabulate \
  ipykernel jupyter nbclient nbformat pyyaml
.venv-calibration/bin/python -m ipykernel install --user --name calibration-blog
```

The Hugging Face rule applies: re-render both posts when you bump this venv.

## The Collinearity posts share one venv

`collinearity` and `collinearity-remedies`, Parts 1 and 2 of one series, pin the kernel
**`collinearity-blog`** over `.venv-collinearity`. Both read the Longley data from
`statsmodels` and the diabetes data from scikit-learn, so neither needs a `data/`
carve-out; each post commits its own copy of the freeze.

```bash
uv venv .venv-collinearity --python 3.12
uv pip install --python .venv-collinearity/bin/python \
  numpy pandas scipy matplotlib scikit-learn statsmodels tabulate \
  ipykernel jupyter nbclient nbformat pyyaml
.venv-collinearity/bin/python -m ipykernel install --user --name collinearity-blog
```

Re-render both posts when you bump this venv. Their widgets load `model.js` and
`widgets.js` as resources, so a widget change needs no re-execution; run the post's
`node posts/<slug>/src/check_model.js` after touching `model.js`, since the prose
quotes its numbers.

## The Two Cultures posts share one venv, one data folder and one module

The five parts of the Breiman series (`two-cultures-breiman-2001`, `-rashomon`,
`-occam-and-bellman`, `-black-box-information`, `-pushback-and-causality`) pin the
kernel **`two-cultures-blog`** over `.venv-two-cultures`. Every data set lives in Part 1's
`data/raw/` (provenance in its `data/README.md`), and every experiment lives in Part 1's
`src/twocultures/` package, which each post imports from `../two-cultures-breiman-2001/src`.

```bash
uv venv .venv-two-cultures --python 3.12
uv pip install --python .venv-two-cultures/bin/python \
  numpy pandas scipy scikit-learn statsmodels matplotlib tabulate pyarrow \
  ipykernel jupyter nbclient nbformat pyyaml
.venv-two-cultures/bin/python -m ipykernel install --user --name two-cultures-blog
```

Four things are not obvious:

- **Expensive results are cached in each post's `cache/`** (parquet or JSON, committed), by
  `twocultures.cache`. A render reads a cached file whenever it exists, so changing an
  experiment means bumping its version tag in the post (`table2_small_v1` → `_v2`) or
  deleting the file. Part 3's `src/warm_cache.py` fills its slowest caches ahead of a
  render (Table 2, the SVMs and the credit models take about ten minutes).
- **Quarto hashes `index.qmd` alone**, so an edit to `src/twocultures/` re-executes nothing.
  Re-render every post that imports the changed function, or a stale cache keeps serving.
- **Widget data are exported from the caches** by each post's `src/export_widget_data.py`,
  run from the post directory before the render that copies them.
- **Part 5's reproduction table reads what Parts 1–4 last wrote.** Each of those posts
  ends with a hidden cell that writes `cache/status.json` (`twocultures.status`), and
  Part 5 loads the four files. Freeze never re-executes Part 5 because a sibling
  changed, so after re-rendering any of Parts 1–4, re-render Part 5 as well.

Re-render all five posts when you bump this venv.

Part 1's Chronos-2 forecasts need torch, which stays out of this venv so that adding
it is not a bump of all five. `src/chronos_forecast.py` runs in its own
`.venv-two-cultures-chronos`, with no kernel, built from `src/requirements-chronos.txt`.
It writes the committed `cache/chronos2_v1.parquet`, which the post only reads. The
recipe is in the script's docstring.

## The When UMAP Lies posts share one venv, one module and one results cache

The four parts (`when-umap-lies`, `-dimension`, `-tuning`, `-gaps-density-holes`) pin
the kernel **`umap-blog`** over `.venv-umap`. Every experiment lives in Part 1's
`src/umaplab/` package (contract in `notes/lab-spec.md`), and every result in Part 1's
`cache/`, which the four posts only read.

```bash
uv venv .venv-umap --python 3.12
uv pip install --python .venv-umap/bin/python numpy scipy pandas pyarrow scikit-learn \
  umap-learn openTSNE pacmap phate ripser matplotlib scanpy tabulate pytest \
  ipykernel jupyter nbclient nbformat pyyaml
SDK=$(xcrun --show-sdk-path)
CXXFLAGS="-isysroot $SDK -I$SDK/usr/include/c++/v1" CFLAGS="-isysroot $SDK" \
  uv pip install --python .venv-umap/bin/python trimap
.venv-umap/bin/python -m ipykernel install --user --name umap-blog
```

Four things are not obvious:

- **TriMap's `annoy` dependency has no arm64 wheel, and the source build is broken.**
  It compiles only with the SDK flags above, and the result returns just the query
  point from every neighbour search. `umaplab.embeddings` therefore hands TriMap exact
  neighbours through its `knn_tuple` argument; a test asserts every method beats
  chance on a Swiss roll, so a silently broken backend fails `pytest`.
- **The experiments run outside the render.** `src/run_experiments.py --all` regenerates
  every cache file (about four hours on 8 cores): the grids, the scaling study, the
  elephant experiment, and last a `derived` step (`umaplab.derived.run_all`) that
  writes the graph-fidelity, gap and seed-pair tables from the grids' results. Runs
  resume by cell id; failed cells are retried on resume, and bumping
  `benchmark.CODE_VERSION` invalidates all of them. Raw downloads (PBMC 3k, MNIST,
  Fashion-MNIST) go to the git-ignored `data/`; the render never needs them, because
  the PBMC reference space Part 1 scores against is cached as
  `cache/elephant/pbmc_reference.npz`.
- **Quarto hashes `index.qmd` alone**, so new results in `cache/` re-execute nothing.
  Re-render every part that reads a changed experiment.
- **Widget data are exported from the caches** by `src/export_widget_data.py`, run from
  the repository root before the render that copies them. Parts 2–4 load Part 1's
  `umapkit.js`, so render with the project render, which recopies it.

Tests: `.venv-umap/bin/python -m pytest posts/when-umap-lies/tests -q`.

## The deep-clustering posts share one venv, one module and one results cache

The three parts (`deep-clustering-dec`, `deep-clustering-idec-vade`,
`deep-clustering-contrastive`) pin the kernel **`deep-clustering-blog`** over
`.venv-deep-clustering`. Every model lives in Part 1's `src/deepclust/` package and every
result in Part 1's `cache/`, which the three posts only read. Torch is in this venv
because the posts import `deepclust` to show its functions; nothing trains at render.

```bash
uv venv .venv-deep-clustering --python 3.12
uv pip install --python .venv-deep-clustering/bin/python torch torchvision numpy scipy \
  pandas pyarrow scikit-learn matplotlib tabulate sentence-transformers pytest \
  ipykernel jupyter nbclient nbformat pyyaml
.venv-deep-clustering/bin/python -m ipykernel install --user --name deep-clustering-blog
```

Four things are not obvious:

- **Training runs outside the render**, on the Mac's GPU (MPS):
  `src/run_experiments.py` (three seeds of every method on MNIST, Fashion-MNIST and
  20 Newsgroups: hours of GPU time, so wrap it in `caffeinate -i -s`, since idle sleep
  stretched runs tenfold), then `src/rerun_check.py` (seed-0 repeats, for the
  run-to-run noise the posts quote), then `src/analysis.py` (seed-0 analyses: distance
  concentration, t-SNE maps, neighbour purity, cluster structure), then
  `src/export_widget_data.py` (the three posts' `widget-data/data.js`). Runs resume by
  file: a `cache/runs/<dataset>/<method>_s<seed>.json` that exists is skipped, so
  delete it to rerun one. Raw downloads, the 20 Newsgroups embeddings and the saved
  models go to the git-ignored `data/`. Of `cache/`, only what a render reads is
  committed (`runs/`, `analysis/`, `snaps/mnist_dec.npz`). `analysis.py` and the
  widget export also need the other snapshots, `cache/preds/` and the models in
  `data/models/`, none of which a clone has, and a plain `run_experiments.py` skips
  every run because the committed `runs/` JSONs exist. Pass `--force` to retrain and
  write them all: it deletes that data set and seed's saved networks so they are
  pretrained afresh (so it refuses `--methods`: every method built on them must rerun),
  and it overwrites `runs/` too, so the posts' numbers will move by the
  run-to-run noise below.
- **MPS is not bit-deterministic.** A seed fixes initialisation, batch order and
  augmentations, but a same-seed rerun still moves accuracy: by under 0.1 point for
  most methods, and by up to about a point on Fashion-MNIST (IDEC, and DEC under Adam,
  which never meets its stopping rule). Changing the seed moves it by up to 18 points,
  so the posts quote seed ranges.
- **Quarto hashes `index.qmd` alone**, so new results in `cache/` re-execute nothing.
  Re-render every part that reads a changed result; Part 3's scoreboard reads them all.
- **Part 2's widget has a model.** After re-exporting widget data, run
  `node posts/deep-clustering-idec-vade/src/check_model.js`, which checks the projected
  mixture integrates to 1 and prints the per-digit readings the prose quotes.

Tests: `.venv-deep-clustering/bin/python -m pytest posts/deep-clustering-dec/tests -q`.

## The representation posts share one venv

`what-is-representation-learning`, `supervised-learning-as-clustering`,
`cluster-assignments-as-features`, `kmeans-triangle-codes` and
`relu-in-triangle-codes` pin the kernel **`replearn-blog`** over `.venv-replearn`:
numpy, pandas, matplotlib and scikit-learn only.

```bash
uv venv .venv-replearn --python 3.12
uv pip install --python .venv-replearn/bin/python numpy pandas matplotlib scikit-learn \
  tabulate ipykernel jupyter nbclient nbformat pyyaml
.venv-replearn/bin/python -m ipykernel install --user --name replearn-blog
```

The first two train their small models inside the render, in seconds. The third reads
`cache/sweep.csv`, written by its `src/run_sweep.py` (a few minutes: hundreds of k-means
fits on California housing), and `data/california_housing.csv.gz`, written by
`src/fetch_data.py` so a render never downloads. Quarto hashes `index.qmd` alone, so a
rerun of the sweep needs an explicit re-render of that post.

`kmeans-triangle-codes` fits three small k-means on digits in the render and reads
everything else from `cache/`:

- `results.csv`, `meta.json` and `sweep.log` from `src/run_experiments.py`: about 80
  minutes on an M1 Pro with six workers, 396 codebooks and 11,682 logistic regressions on
  digits, UCI Letter and Fashion-MNIST. The log is the only per-cell record of fits
  that stopped at lbfgs's iteration cap, so redirect stdout to it, and start from an
  empty `results.csv`: a resumed run does not write `meta.json`.
- `timing.csv` from `src/time_encoders.py`.
- `convergence_check.csv`, `penalty_check.csv`, `rowl2_check.csv` and
  `baseline_check.csv` from `src/check_penalty.py`, which reruns parts of the sweep
  with every fit logged or at every half-decade C, about 15 minutes in all.

All of them read `data/letter.npz` and `data/fmnist.npz`, which `src/fetch_data.py`
downloads from OpenML; `data/` stays ignored, since Fashion-MNIST's file is about 35 MB. The
widget's numbers come from `model.js`; run
`node posts/kmeans-triangle-codes/src/check_model.js` after touching it.

`relu-in-triangle-codes` scores its codes on digits in the render, in about a minute, and
reads the other eight datasets from `cache/ablation.csv`. `src/ablate_relu.py` writes that
file in about three hours, in an environment of its own: it needs the PyPI package
`classification-by-clustering` at a pinned version, and its docstring has the command.
`src/draw_steps.py` draws the cover, which is also the post's Figure 1.

## The Variable Encoding posts share one venv, one R environment and one package

The eight parts (`variable-encoding-*`) pin the kernel **`variable-encoding-blog`**
over `.venv-variable-encoding`. Their shared assets live outside `posts/`, in
`series/variable-encoding/` (its `README.md` maps the folder): the `vencoding`
package, which the venv installs editable, so posts write `import vencoding` with no
`sys.path` line; the experiment runs and their cache; the bibliography; and the data.

```bash
uv venv .venv-variable-encoding --python 3.12
uv pip install --python .venv-variable-encoding/bin/python \
  numpy pandas scipy scikit-learn matplotlib tabulate torch keras tensorflow \
  ipykernel jupyter nbclient nbformat pyyaml
uv pip install --python .venv-variable-encoding/bin/python -e series/variable-encoding/python
.venv-variable-encoding/bin/python -m ipykernel install --user --name variable-encoding-blog
CONDA_SUBDIR=osx-arm64 ~/miniconda3/bin/conda env create -y \
  -p .renv-variable-encoding -f series/variable-encoding/R/environment.yml
```

That is all a render needs: the data, the experiment cache and the widget data are
committed. Regenerating them is a separate, deliberate step, because it overwrites the
numbers the frozen posts quote:

```bash
# data: download the raw files listed in prepare_data.py's RAW_URLS into
# series/variable-encoding/data/raw/ first; ames and yeast come from OpenML
.venv-variable-encoding/bin/python series/variable-encoding/python/prepare_data.py adult wine
# experiments, then the widget data built from their cache
caffeinate -i -s .venv-variable-encoding/bin/python -m vencoding.runs.categorical
caffeinate -i -s .venv-variable-encoding/bin/python -m vencoding.runs.many_levels
caffeinate -i -s .venv-variable-encoding/bin/python -m vencoding.runs.leakage
caffeinate -i -s .venv-variable-encoding/bin/python -m vencoding.runs.numeric
caffeinate -i -s .venv-variable-encoding/bin/python -m vencoding.runs.class_targets
caffeinate -i -s .venv-variable-encoding/bin/python -m vencoding.runs.multilabel
caffeinate -i -s .venv-variable-encoding/bin/python -m vencoding.runs.regression
caffeinate -i -s .venv-variable-encoding/bin/python -m vencoding.runs.head_to_head
.venv-variable-encoding/bin/python -m vencoding.runs.widgets
```

Four things are not obvious:

- **Keras needs TensorFlow installed, whatever the backend.** Its `StringLookup` layer
  imports TensorFlow even under JAX, so the posts set `KERAS_BACKEND=tensorflow` in
  their first cell and feed string inputs as `tf.constant` or `tf.data` objects.
- **The toolkit sections run real R**, from `.renv-variable-encoding` (R 4.5 with
  recipes, embed, textrecipes, lme4 and tidymodels from conda-forge), through
  `vencoding.rbridge`. No render needs text2vec, which `textrecipes::step_dummy_hash`
  loads; `R/environment.yml` says how to compile it if you want that step. Call
  the env's own `conda` binary: the shell function `conda` can fail with
  `__conda_exe: permission denied`.
- **The data are committed** under `series/variable-encoding/data/` (provenance in its
  `README.md`). `prepare_data.py` rebuilds only the datasets it is named: Adult and
  wine from raw files in `data/raw/`, which git ignores, and Ames and yeast from
  OpenML. A render never downloads.
- **The experiments are manual runs**, not render steps. `vencoding.runs.<part>` trains
  five seeds of every configuration and writes `cache/`; `vencoding.runs.widgets`
  turns the cache into each post's `widget-data/data.js`. Quarto hashes `index.qmd`
  alone, so a rerun needs an explicit re-render of the parts that read it. The
  runs take minutes, hence the `caffeinate -i -s`.

## The Contrasting Clusters posts share one venv, one R environment and one package

The sixteen parts (`contrasting-clusters-*`) pin the kernel
**`contrasting-clusters-blog`** over `.venv-contrasting-clusters`. Their shared assets
live outside `posts/`, in `series/contrasting-clusters/` (its `README.md` maps the
folder): the `contrasting` package, which the venv installs editable, so posts write
`import contrasting` with no `sys.path` line; the R scripts; the bibliography; and the
data.

```bash
uv venv .venv-contrasting-clusters --python 3.12
uv pip install --python .venv-contrasting-clusters/bin/python numpy scipy pandas \
  scikit-learn matplotlib tabulate statsmodels scanpy anndata shap dcor diptest \
  scikit-bio gglasso palmerpenguins pyarrow pyyaml pytest ipykernel jupyter nbclient nbformat
uv pip install --python .venv-contrasting-clusters/bin/python -e series/contrasting-clusters/python
.venv-contrasting-clusters/bin/python -m ipykernel install --user --name contrasting-clusters-blog
CONDA_SUBDIR=osx-arm64 conda env create -p .renv-contrasting-clusters \
  -f series/contrasting-clusters/R/environment.yml
PATH="$PWD/.renv-contrasting-clusters/bin:$PATH" \
  .renv-contrasting-clusters/bin/Rscript series/contrasting-clusters/R/install.R
.venv-contrasting-clusters/bin/python -m contrasting.data   # PBMC 3k, 20 Newsgroups
```

Five things are not obvious:

- **R runs from Python, not as a second kernel.** Methods that exist only in R
  (the selective tests in clusterpval, KmeansInference and CADET; vegan) are scripts in `series/contrasting-clusters/R/`
  that read and write JSON; `contrasting.rbridge.run` calls them with the R 4.5 in the
  conda environment `.renv-contrasting-clusters`, because the system R (4.0.5) is too
  old for current CRAN. A post that uses R therefore needs both environments to
  re-execute.
- **The R environment is native arm64, built from an x86_64 conda.** This machine's
  Miniconda is an x86_64 build, and an x86_64 R cannot compile packages against the
  arm64 Command Line Tools, so `CONDA_SUBDIR` picks arm64 packages and the `PATH`
  prefix puts the environment's own compilers in front of R CMD INSTALL. The
  environment cannot be moved with `mv`, because R records its prefix; rebuild it at
  the new path. Don't run an R install while Quarto renders: Quarto walks the folder
  and fails on R's transient `00LOCK-*` directories. ClusterDE does not install yet
  (its graphics dependencies fail to compile; see `series-progress.md`).
- **Quarto hashes `index.qmd` alone**, so an edit to the package or an R script
  re-executes nothing. Re-render every part that calls the changed function.
- **The requirements.txt omits the package itself**: `uv pip freeze` writes it as an
  editable `file://` line with this machine's path, so each part's file drops that line
  and says how to install it.
- **Only `penguins.csv` is committed.** PBMC 3k (31 MB) and 20 Newsgroups (15 MB) are
  over the pre-commit size cap, so they download to the git-ignored `data/`. A clone
  renders the parts from `_freeze/` without them; re-executing a part that reads them
  needs the fetch line above first.

## The Statistics for Categorical Data posts share one venv and one data file

The four parts (`categorical-data-one-variable`, `-ordered-pairs`, `-unordered-pairs`,
`-many-variables`) pin the kernel **`categorical-blog`** over `.venv-categorical`. All
four read `series/categorical-data/data/housing.csv` (`MASS::housing`, committed) by
relative path, and each commits its own copy of the freeze.

```bash
uv venv .venv-categorical --python 3.12
uv pip install --python .venv-categorical/bin/python \
  numpy pandas scipy statsmodels matplotlib tabulate \
  ipykernel jupyter nbclient nbformat pyyaml
.venv-categorical/bin/python -m ipykernel install --user --name categorical-blog
```

Re-render all four posts when you bump this venv.

## The Linear SCM posts share one venv and two data files

The five parts (`linear-scm-edit-the-program`, `-hidden-parent`, `-one-dial`,
`-extra-column`, `-varying-effects`) pin the kernel **`linear-scm-blog`** over
`.venv-linear-scm`. They model in plain NumPy, so the venv holds no statistics package.
They read `series/linear-scm-mixed-effects/data/*.csv` (committed) by relative path.

```bash
uv venv .venv-linear-scm --python 3.12
uv pip install --python .venv-linear-scm/bin/python \
  -r posts/linear-scm-edit-the-program/requirements.txt
.venv-linear-scm/bin/python -m ipykernel install --user --name linear-scm-blog
```

Several functions appear in more than one part, and the widgets repeat the estimators in
JavaScript, and the covers draw their numbers. After a change to a code cell, run the four
scripts that `series/linear-scm-mixed-effects/README.md` lists, then re-render all five.

## The Favorable Games posts share one venv, one R environment and one package

The ten parts (`favorable-games-*`) and the standalone post
`gamblers-fortune-three-ways` pin the kernel **`favorable-games-blog`** over
`.venv-favorable-games`. Their shared assets live outside `posts/`, in
`series/favorable-games/` (its `README.md` maps the folder): the `favgames` package,
which the venv installs editable so that posts write `from favgames import ...` with no
`sys.path` line; the labs' models; the checks; the cache; and the data.

```bash
uv venv .venv-favorable-games --python 3.12
uv pip install --python .venv-favorable-games/bin/python \
  -r posts/favorable-games-spy-leaps/requirements.txt
uv pip install --python .venv-favorable-games/bin/python -e series/favorable-games/python
.venv-favorable-games/bin/python -m ipykernel install --user --name favorable-games-blog
CONDA_SUBDIR=osx-arm64 ~/miniconda3/bin/conda env create -y \
  -p .renv-favorable-games -f series/favorable-games/R/environment.yml
```

That is all a render needs: every part reads results that are committed in `cache/`.
Rebuilding them is a separate, deliberate step, because it overwrites the numbers that
the posts quote. Parts 8 and 10 need packages that no render should carry, so they have a
second venv, with no kernel:

```bash
uv venv .venv-favorable-games-pipeline --python 3.12
uv pip install --python .venv-favorable-games-pipeline/bin/python \
  -r series/favorable-games/python/requirements-pipeline.txt
uv pip install --python .venv-favorable-games-pipeline/bin/python -e series/favorable-games/python
caffeinate -i .venv-favorable-games/bin/python -m favgames.runs.race_best          # Part 6
.venv-favorable-games-pipeline/bin/python -m favgames.runs.elec_bets               # Part 8
.venv-favorable-games-pipeline/bin/python -m favgames.runs.fetch_sp500             # Part 9
.venv-favorable-games/bin/python -m favgames.runs.sp500_days
.venv-favorable-games/bin/python -m favgames.runs.sp500_starts
.venv-favorable-games/bin/python -m favgames.runs.sp500_short_pasts
.venv-favorable-games-pipeline/bin/python -m favgames.runs.fetch_options           # Part 10
.venv-favorable-games-pipeline/bin/python -m favgames.runs.leaps_years
```

- **LightGBM needs `libomp` on a Mac** (`brew install libomp`).
- **Some downloads stay out of git**: Yahoo's prices, and the file with the option prices.
  `series/favorable-games/README.md` says why. The series that the posts read are derived
  from them and committed.
- **Run one check script per part**: `series/favorable-games/checks/run_part.sh <N> <slug>`
  computes every hand-written number again, tests the lab, and renders the post.
- **Install `favgames` editable.** `favgames.paths` finds the repository from the
  package's own location, and `favgames.rbridge` runs R from
  `.renv-favorable-games/bin/Rscript` at the repository root. Under a non-editable
  install neither is found.
- **The R tabs run real R** (R 4.5, base R only) through `favgames.rbridge`. The tests
  also need `jsonlite` and `testthat`, which `R/environment.yml` installs.

## The JEPA lessons and labs share a directory and a kernel

Only `posts/jepa-series/index.qmd` appears in the listing. Its two Observable
experiments run in the browser. The listing check follows links from that
introduction to all eight rendered lessons. The short route visits the disk,
handwriting and failure cases. The other lessons are independent extensions.

The guide and each lesson use `compare.js` to attach a prediction question to
one experiment. Both replay buttons set the experiment’s own controls, so a
change to the model also changes what the reader sees. Keep the feedback and
the expected readouts in `src/check-labs.cjs` in step with those settings.

The eight named files in `posts/jepa-series/` share `requirements.txt`. Each runs
independently on CPU. Parts 1, 1A, 1B, 4 and 5 use NumPy.
Parts 2, 2B and 3 also use PyTorch. Parts 2 and 5 plot with Matplotlib. The Observable cells use the site's
widget kit. The build requires no dataset downloads.

The two handwriting archives retain UCI's training and test rows, with the
digit label last. The [optical scans](https://doi.org/10.24432/C50P49) and
[pen strokes](https://doi.org/10.24432/C5MG6K) both use CC BY 4.0. Each lesson
links to its inputs. To verify and repack the raw files and rebuild the new cover
plots, run `.venv-jepa-series/bin/python posts/jepa-series/src/prepare.py --download`.
Omit `--download` to redraw from local data. A data change needs a fresh execution
of the affected pages, since Quarto only hashes the source text.

Part 5 reads `limits.npz` offline. To check the UCI archive hashes and repack
Wine, Sonar and Landsat, run
`.venv-jepa-series/bin/python posts/jepa-series/src/prepare_limits.py`.
Then run `make render-post SLUG=jepa-series PAGE=part-5-limits` to recompute
the 72 comparisons, regenerate the figure and embed the widget data.

```bash
uv venv .venv-jepa-series --python 3.12
uv pip install --python .venv-jepa-series/bin/python -r posts/jepa-series/requirements.txt
.venv-jepa-series/bin/python -m ipykernel install --user --name jepa-series-blog
make check-quarto
QUARTO_PYTHON="$PWD/.venv/bin/python" "$(make -s which-quarto)" render posts/jepa-series \
  > render-post.log 2>&1 || { tail -40 render-post.log; exit 1; }
make render
```

The directory render refreshes changed lessons and their separate freeze records. For a single edit, render
just that file with the pinned binary before rebuilding the site. For example,
`make render-post SLUG=jepa-series PAGE=part-4-two-rooms` runs the lab.
`make freeze-realign` looks for `index.qmd`.

For a browser check, run `make serve`. With Playwright and its Chromium browser
installed, run `node posts/jepa-series/src/check-labs.cjs` in a second terminal.
The optional argument is the site's base URL with a trailing slash. The check
exercises all sixteen widgets, including the linear projections, gradient step,
regularisation penalties, 64 feature errors on one image, every mask position and
every pen trial. It opens the folded explanations, tries all 27 answers by
keyboard and replays both cases for every question. It checks all 72 settings
in the last lab and tests the maths and layouts on laptops and desktops in
both themes. Playwright stays out of the Python environment and the published
pages.

## The Going Bayesian posts render light and compute heavy

Parts 3 to 7 (`does-going-bayesian-pay`, `going-bayesian-r-and-python`,
`going-bayesian-one-more-term`, `going-bayesian-on-big-data`, `going-bayesian-on-images`)
pin the kernel **`bayes-pays-blog`** over `.venv-bayes-pays`. A render only reads each post's committed
`cache/`, so that venv has no Stan and no R in it. Parts 1 and 2 (`bayesian-shrinkage`,
`bayesian-model-averaging`) have an ordinary venv each, from their own `requirements.txt`.

```bash
uv venv .venv-bayes-pays --python 3.12
uv pip install --python .venv-bayes-pays/bin/python \
  -r posts/does-going-bayesian-pay/requirements.txt
.venv-bayes-pays/bin/python -m ipykernel install --user --name bayes-pays-blog
```

Rebuilding the caches of Parts 4 to 6 takes two more environments, about 3 GB together:

```bash
uv venv .venv-going-bayesian --python 3.12
uv pip install --python .venv-going-bayesian/bin/python \
  -r series/going-bayesian/python/requirements.txt
CONDA_SUBDIR=osx-arm64 ~/miniconda3/bin/conda env create -y \
  -p .renv-going-bayesian -f series/going-bayesian/R/environment.yml
cd posts/going-bayesian-r-and-python       # then the same in going-bayesian-one-more-term
caffeinate -i ../../.venv-going-bayesian/bin/python src/example.py
caffeinate -i ../../.venv-going-bayesian/bin/python src/run_benchmark.py --workers 6
caffeinate -i ../../.venv-going-bayesian/bin/python src/run_tools.py   # Part 5: run_timing.py
../../.venv-going-bayesian/bin/python src/my_glmnet.py                 # Part 4 only
cd ../going-bayesian-on-big-data
../../.venv-going-bayesian/bin/python src/fetch_data.py                # 1 GB, into data/
caffeinate -i ../../.venv-going-bayesian/bin/python src/run_benchmark.py
caffeinate -i ../../.venv-going-bayesian/bin/python src/run_stan.py
```

Part 7 needs PyTorch and a GPU instead. The benchmark took about three hours on an M1 Pro
and resumes where it stopped:

```bash
uv venv .venv-going-bayesian-images --python 3.12
uv pip install --python .venv-going-bayesian-images/bin/python \
  -r series/going-bayesian/python/requirements-images.txt
cd posts/going-bayesian-on-images
../../.venv-going-bayesian-images/bin/python src/fetch_data.py                # 42 MB
caffeinate -i ../../.venv-going-bayesian-images/bin/python src/run_benchmark.py
rm -f cache/{timing,longer,exact}.csv   # run_checks.py keeps any table it finds
caffeinate -i ../../.venv-going-bayesian-images/bin/python src/run_checks.py  # timings: run it alone
../../.venv-going-bayesian-images/bin/python src/collect.py
```

Five things are not obvious about Parts 4 to 6:

- **PyStan may stop at `'sstream' file not found` on a Mac.** Command Line Tools can hold a
  partial copy of the C++ headers that hides the SDK's. The scripts point
  `CPLUS_INCLUDE_PATH` at the SDK, and unset it again for R, whose conda compiler breaks
  with it. Reinstalling the Command Line Tools cures it.
- **Every split runs in a process of its own.** PyStan names a compiled model after the
  path of the Python that asks for it, and leaves helper processes behind. A joblib pool
  made it compile the same model twice at once, which fails, and then never exited.
- **brms runs on cmdstanr**, set by `options(brms.backend = "cmdstanr")`. The compiled
  models are kept in `cache/parts/stan/`, which git ignores.
- **Give PyStan a starting point on big counts.** The posterior for 31 million ratings is a
  needle. In one run from random starts, one PyStan chain in four was still stuck after
  nine minutes, when the others had needed 26 seconds. `run_stan.py` starts PyStan at the
  plain average. brms keeps its own random starts and has not stuck so far.
- **Timings need a quiet machine**, so run `run_tools.py`, `run_timing.py` and
  `run_stan.py` alone. Benchmarks can share the machine: they are resumable and record no
  times.

## The tabular foundation models post runs its benchmark outside the render

`tabular-foundation-models` uses `.venv-tabular-fm` (kernel `tabular-fm-blog`, Python
3.12). A render trains a three-weight toy network and scores predictions that are
already in `cache/`, so it takes seconds and downloads nothing. The scripts in `src/`
write that cache, and they do need the real models:

```bash
cd posts/tabular-foundation-models
py=../../.venv-tabular-fm/bin/python
$py src/heart.py                                        # fetch the four UCI files
$py src/benchmark.py cpu "CatBoost" "CatBoost tuned"    # about 15 minutes
$py src/benchmark.py cpu TabPFN-2                       # about 11 minutes
$py src/benchmark.py mps TabICL TabDPT Causilo
$py src/tiny.py                                         # weight hashes
$py src/latency.py                                      # best on a quiet machine
```

- **Weights download on first use**: TabICL 0.1 GB, TabDPT 0.25 GB, Causilo 1.1 GB. The
  Causilo weights carry a non-commercial licence.
- **TabPFN-2 is scored on the CPU.** On the Mac GPU its probabilities moved by up to
  0.045; the other three agree on both devices to six decimals.
- **TabPFN after version 2 needs a licence accepted by a person** at
  <https://ux.priorlabs.ai>, then `TABPFN_TOKEN` in the environment for the first
  download. The package also writes that token to `~/.cache/tabpfn/auth_token`. With the
  licence accepted, the model name `TabPFN` runs version 3.5 through the same scripts.
- **Rerun one model at a time.** Each script writes one file per model, so a new version
  of one package does not disturb the others.

## The ensembles and mixture-of-experts posts share one venv

`bagging-blending-stacking-moe` and `mixture-of-experts` use `.venv-ensembles` (kernel
`ensembles-blog`, Python 3.12), and carry the same `requirements.txt`. Their renders read
stored results from `cache/`. The long runs happen outside, and finished pieces stay in
each post's `data/parts/`, which git ignores: delete a piece to run it again, or the
folder to start over.

**The ensembles post.** A render only counts mistakes in `cache/` and prints functions
from `src/ensembles.py`, so it takes seconds.

```bash
cd posts/bagging-blending-stacking-moe
py=../../.venv-ensembles/bin/python
$py src/fetch_data.py                          # MNIST and Fashion-MNIST from OpenML
caffeinate -i $py src/run_experiments.py       # over an hour; resumes if stopped
$py src/draw_diagrams.py                       # the four diagrams
```

**The mixture-of-experts post.** A render trains the small crash model afresh with
`src/moe.py`, and reads the scores and the two larger models from `cache/`.

```bash
cd posts/mixture-of-experts
py=../../.venv-ensembles/bin/python
$py src/check_moe.py                           # scikit-learn's own tests, and the maths
$py src/fetch_data.py                          # four of the six data sets
caffeinate -i $py src/run_benchmark.py         # three hours or so; resumes if stopped
```

- **Quarto hashes `index.qmd` alone**, so a change to `cache/`, `src/` or `figures/`
  re-executes nothing. Run `make render-post` after one.
- **A change to `moe.py` starts a new folder in `data/parts/`.** After a change to
  `run_benchmark.py`, clear the folder yourself, or the new scores mix two versions. Stop a
  run with care too: its worker processes can outlive it and go on writing there.

## The How Machines Learn to Speak posts share one venv and one package

The eleven parts (`how-machines-speak-*`) pin the kernel **`how-machines-speak-blog`**
over `.venv-how-machines-speak`. Their shared assets live outside `posts/`, in
`series/how-machines-speak/` (its `README.md` maps the folder): the `hmspeak` package,
which the venv installs editable; the labs; the audio; the checks; and the cache. The
hub, `series/how-machines-speak/index.qmd`, runs no Python.

```bash
uv venv .venv-how-machines-speak --python 3.12
uv pip install --python .venv-how-machines-speak/bin/python \
  -r posts/how-machines-speak-numbers-in-a-word/requirements.txt
uv pip install --python .venv-how-machines-speak/bin/python -e series/how-machines-speak/python
.venv-how-machines-speak/bin/python -m ipykernel install --user --name how-machines-speak-blog
```

That is all a render needs: NumPy, SciPy and Matplotlib, with the audio and every slow
result committed. The speech models have a second venv, with no kernel, which no render
touches:

```bash
uv venv .venv-how-machines-speak-synth --python 3.12
uv pip install --python .venv-how-machines-speak-synth/bin/python \
  -r series/how-machines-speak/python/requirements-synthesis.txt
```

- **A render downloads nothing and loads no model.** The 2.75 GB corpus archive and
  470 MB of model files stay in the git-ignored `series/how-machines-speak/data/`. The
  series `README.md` lists where each comes from and the command that reads it.
- **Regenerating changes what the pages say.** `make_synth.py` draws new readings from
  Piper on every run, and `bench_local.py` times this machine, so run either on purpose,
  on a quiet machine, and render the parts that quote them afterwards.
- **Install `hmspeak` editable.** `hmspeak.paths` finds the series folder from the
  package's own location.
- **Run the checks with `series/how-machines-speak/checks/run_all.sh`** (Python tests and
  each lab's node check) and `browse_all.sh` (every page in headless Chrome under the
  `/ml-blog/` prefix, one at a time).

## The AlphaTensor posts run no Python and share one model

`alphatensor-matmul-cube`, `alphatensor-seven-multiplications` and
`alphatensor-tensor-game` have no `jupyter:` field, no kernel and no freeze record.
Their numbers come from one `model.js`, and their 3D picture from one `cube.js`; both
live in Part 1's folder, listed in its `resources:`, and Parts 2 and 3 load them with
`<script src="../alphatensor-matmul-cube/model.js">`. So a change to either file reaches
all three posts, and a single-document render of Part 2 or 3 does not recopy them: use
the project render.

After touching `model.js`, run all three check scripts, which assert as well as print:

```bash
for s in matmul-cube seven-multiplications tensor-game; do
  node posts/alphatensor-$s/src/check_model.js
done
```

`post.css` is three identical copies, one per post. Each post's static figure and
cover come from its `src/make_figures.py` (`uv run --no-project --with matplotlib`).

## One post calls a live API

`llm-agents-from-first-principles` runs an LLM agent against Groq's free tier, so
re-executing it needs `GROQ_API_KEY`. Its `.venv-llm-agents` holds only Quarto's
execution stack, since `agent.py` is stdlib-only. A *project* render never re-executes
it, so a keyless clone renders the site fine; only a single-document render needs the
key.

Its captured transcripts are one sample from a stochastic policy, not a reproducible
fixed point: re-rendering legitimately changes published output even at
`temperature=0`. Don't re-render it to "refresh" anything, and never hand-edit the
transcripts.

## `posts/<slug>/src/` — assets built outside the render

Some posts carry a `src/` of scripts that run *ahead of* the render, with their output
committed: figure generators (`metagenomics`, `voice-ai-architectures-2026`), audio
generators (`open-source-tts-history`, `llm-agent-memory`, which write the committed
`audio/*.mp3`), photo preparation (`kite-shape-analysis`), full module sets
(`bayesian-bootstrap`, `svd-rotate-stretch-rotate`, `explainability-localization`), and
`export_widget_data.py` scripts that write the JSON behind a post's interactive widget.
List them with `ls -d posts/*/src/`.

These are **not** executed by Quarto and are not covered by `_freeze/` or
`make check-posts`. Regenerating an asset means running the script yourself and
committing the result. They may carry their own dependency pin
(`open-source-tts-history/src/requirements-audio.txt`) and their own venv with no
kernel and no post pinning it — `.venv-kokoro` exists solely to run `make_audio.py`,
which is why it looks orphaned next to the kernel-backed venvs.

Covers are not drawn here: `scripts/make_cover.py` writes `cover.png` from the map in
`scripts/cover_sources.yml`.

## World Models

The guide at `posts/world-models-series/index.qmd` links to nine CPU lessons.
The browser experiments use the widget kit. Each lesson generates its own
synthetic trials with no network access. The NumPy cells use a shared Python 3.12
kernel with a separate freeze record for each lesson.

```bash
# From the worktree, keep the kernel environment in the main checkout.
root="$(git worktree list --porcelain | sed -n '1s/^worktree //p')"
uv venv "$root/.venv-world-models-series" --python 3.12
ln -s "$root/.venv-world-models-series" .venv-world-models-series
uv pip install --python .venv-world-models-series/bin/python -r posts/world-models-series/requirements.txt
"$root/.venv-world-models-series/bin/python" -m ipykernel install --user --name world-models-series-blog
make render-post SLUG=world-models-series PAGE=part-6-two-rooms
make render
make check
```

Set `PAGE` to the stem of the lesson you edited. Omitting it renders the guide.
For the figures and the fitted listing image, run these commands before rendering.

```bash
.venv-world-models-series/bin/python posts/world-models-series/src/figures.py
.venv-world-models-series/bin/python scripts/make_cover.py posts/world-models-series
```

After `make serve`, run `node posts/world-models-series/src/check-labs.cjs` with
Playwright and Chromium installed. Pass the site base URL as the first argument
when using a different port. The checks cover all thirteen experiments,
including the prediction prompts, reward
updates, simulated trips, policy training, hidden openings and memory readout.
They also check maths, links, figures and layouts on laptops and desktops in both themes.
If the neuron training changes, update the rounded checkpoints
in `widgets.js` and the expected values in the browser checks together.

## The forecast evaluation series renders from saved results

The guide and its eleven parts share one folder, `posts/ts-metrics-series/` (`index.qmd`
and `part-01-….qmd` to `part-11-….qmd`), and pin the kernel **`ts-metrics-series-blog`**
over `.venv-ts-metrics`. The folder's own `AGENTS.md` maps it and lists its traps, and
its `Makefile` wraps every command.

```bash
# in the main checkout, so that the kernel outlives the worktree
make -C posts/ts-metrics-series setup    # the venv from requirements.txt, and the kernel

# in a worktree: link the venv, then work from the series folder
root="$(git worktree list --porcelain | sed -n '1s/^worktree //p')"
ln -s "$root/.venv-ts-metrics" .venv-ts-metrics
cd posts/ts-metrics-series
make data        # 19 MB of public files into data/raw/, checked against data/manifest.json
make artifacts   # the experiments: results to artifacts/   [PARTS="part03 part04"]
make verify      # lint, the tests, and the 1,000-word limit
make render      # the twelve pages, one at a time
make browser     # press every widget in headless Chrome, light and dark
```

- **A page prints saved results.** The experiments in `src/ts_metrics_eval/experiments/`
  write JSON under `artifacts/`; a page reads its file and prints numbers from it, and
  its widget reads a second file. So a render takes seconds and needs no download.
- **Parts 1 and 2 also run one short example each,** in view of the reader: a ridge on
  lags over AirPassengers and over the lynx series, about a second in all. Those two
  files (4.5 kB) are tracked under `data/raw/`. A page must load no other raw file, and
  `tests/test_claims.py` fails if one does.
- **Re-render a page after its artifact changes.** Quarto keys stored output on the
  `.qmd` alone, so the project render keeps the old numbers. The series' `make render`
  runs each page's code again.
- **The package is not installed.** Pages put `src/` on the path themselves, and every
  `make` recipe sets `PYTHONPATH=src`.
- **The rest of `data/raw/`, and `data/cache/`, are git-ignored.** Each download keeps
  its own terms, listed in `data/manifest.json`; the stock prices may not be passed
  on, so only portfolio-level numbers reach `artifacts/`.
- **Without the downloads an experiment runs on a made-up stand-in,** and the page built
  from it says so in a notice. `TSM_OFFLINE=1` forbids downloading. Do not commit
  artifacts built that way.
- **`make test` needs Node 22.7 or newer** for the checks that run the widgets'
  JavaScript against the package; without it those are skipped. `make browser` needs
  Node and Google Chrome.
