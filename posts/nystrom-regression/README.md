# Nyström regression: a series in three parts

| File | What it holds |
|---|---|
| `01-nystrom-regression-basics.qmd` | exact kernel ridge regression against Nyström: time, memory, error, three failures |
| `02-nystrom-and-svms.qmd` | support vectors against landmarks, the feature map, a linear SVM on it |
| `03-nystrom-and-rkhs.qmd` | the RKHS view, bias and variance, uniform against leverage and greedy landmarks |
| `_metadata.yml` | what the parts share: author, freeze setting, series navigation |
| `figs/` | every figure and cover, written by the code cells of the parts |
| `requirements.txt` | the exact package versions behind the numbers |

The landing page is `series/nystrom-regression/index.qmd`. It holds the table of symbols.

## Build

Run everything from the repository root. The environment and its kernel, once:

```bash
uv venv .venv-nystrom --python 3.12
uv pip install --python .venv-nystrom/bin/python -r posts/nystrom-regression/requirements.txt
.venv-nystrom/bin/python -m ipykernel install --user --name nystrom-blog
```

One part (this always runs its code, in under a minute):

```bash
make render-post SLUG=nystrom-regression PAGE=01-nystrom-regression-basics
```

The whole site, which is what gets committed:

```bash
make render
```

`make render` reuses the stored output in `_freeze/` for a part whose source has not
changed. The seeds are fixed, so a new run gives the same data and errors. The timings
change from run to run: after any re-run, read the sentences around `tbl-tradeoff`,
`fig-scaling` and `tbl-svms` again.

`make check-posts` looks at `posts/*/index.qmd` and at `*-series/part-*.qmd`, so it does
not check these files for stale output. Run `make render` after every edit.

## Word counts

The limit is 1,000 words of prose a part.

```bash
for part in posts/nystrom-regression/0*.qmd; do
  make -s wordcount PATHS="$part" ARGS="--limit 1000"
done
```

| Part | Body | Captions | Total |
|---|--:|--:|--:|
| 1 | 824 | 62 | 886 |
| 2 | 836 | 35 | 871 |
| 3 | 812 | 64 | 876 |

Counted: text, headings, lists, hand-written tables and captions. An inline formula or
number counts as one word. Not counted: front matter, code, displayed equations, the
navigation line, alt text and the references.
