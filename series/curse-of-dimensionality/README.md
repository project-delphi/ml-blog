# Reproducing The Curse of Dimensionality

The nine posts use the same Python 3.12 kernel, `dimension-blog`. Run the commands from the project root in a sibling worktree. Each post carries a copy of the environment freeze. The experiments use NumPy, SciPy and scikit-learn's bundled datasets. They require no dataset downloads.

## Environment

For a new environment, keep the interpreter and kernel in the main checkout as described in [ENVIRONMENTS.md](../../ENVIRONMENTS.md). Use the existing base environment's interpreter.

```bash
root="$(git worktree list --porcelain | sed -n '1s/^worktree //p')"
envdir="$root/.venv-dimension"
uv venv --python "$root/.venv/bin/python" "$envdir"
uv pip install --python "$envdir/bin/python" -r posts/dimension-neighbourhoods/requirements.txt
"$envdir/bin/python" -m ipykernel install --user --name dimension-blog
ln -s "$envdir" .venv-dimension
```

## Rebuild

The initial project render uses the committed grids and freeze records. Rebuild the grids only when regenerating the measurements. The last application command performs the fixed test comparison. It is separate so that working on the validation grid cannot use the test results for tuning.

```bash
py=.venv-dimension/bin/python
src=series/curse-of-dimensionality
"$py" "$src/geometry.py"
"$py" "$src/applications.py"
"$py" "$src/checks.py"
"$py" "$src/applications.py" --final
"$py" "$src/figures.py"
for d in posts/dimension-*; do
  "$py" scripts/make_cover.py "$d" || break
done
```

The numerical tables in `widget-data/data.js` feed the labs, the figure generator and the inline readings. The only separate result is Part 9's `holdout.json`. The figure generator writes a source plot in every post. The cover registry fits these plots to 1200 by 630 pixels. For a kernel change, freeze the new versions into all nine requirements files.

Quarto hashes the post source alone. After changing a grid, the holdout or the environment, explicitly execute every affected post before rebuilding the project. With a clean base and the real kernel installed, the full refresh is

```bash
for d in posts/dimension-*; do
  make render-post SLUG="${d##*/}" > "/tmp/${d##*/}-render.log" 2>&1 || break
done
make wordcount PATHS="posts/dimension-*" ARGS="--limit 899"
make render > /tmp/dimension-render.log 2>&1
make check
make check-posts
for d in posts/dimension-*; do
  .venv/bin/python scripts/docs_query.py post "${d##*/}"
  .venv/bin/python scripts/docs_query.py widget "${d##*/}"
done
```

## Design

- `common.py` fixes seeds and row ordering. Reserve a stratified fifth with seed 71. Draw a stratified validation quarter of the remainder with seed 17 in Parts 1–8 and seeds 17, 29 and 43 in Part 9. IDs are zero-based archive indices. Sort training IDs before a stable distance sort. Use the lowest digit on tied votes.
- The noise generator draws columns before rows. For a given dataset, every larger perturbation contains the earlier columns. Parts 1, 2, 6 and 9 measure a Digits block in units of four on-pixels. A common factor has no effect on a CV. Parts 3 and 5 use the original counts for the raw spectrum and total ink. Parts 7 and 8 standardise the original columns inside the training split before appending noise.
- Part 2 simulates the exact distribution of independent squared distances separately from the nested query candidates. Part 3 simulates in principal coordinates, since rotation preserves distance. Sample flags identify training or simulated spectra. The empirical CV in the plots uses distinct pairs with equal weights and population standard deviation. The identity check explicitly adds self-pairs and verifies the factor for omitting them.
- Part 4 uses 16 independent runs per law and dimension, with nested samples within a run. Part 5 reuses Gaussian draws and signs for paired histograms. Row rescaling gives length √d. Its normalised CV follows from sign and permutation symmetry. The plots pool the tail at the upper endpoint.
- Part 6 shows the first 20 validation IDs and scores all 360. Part 7 stores the class-ordered squared-distance matrix divided by the training median to seven decimal places for display. The SVM fits use full precision. Part 8 pairs eight initialisations on one split in each of 16 settings. Only the initial centres vary within a setting. The linear readout uses unscaled triangle features. See [Kalia's implementation](https://github.com/project-delphi/classification-by-clustering/blob/main/src/cbc/encoders.py) for the stacked variant and its additional scaling.
- Part 9 refits each of six representations and four classifiers for each of three datasets, two noise settings and three split seeds. The forest seed stays at zero. Standard deviations use divisor three. The selection rule orders training ANOVA F statistics, breaking ties by column index. The fixed last comparison is five neighbours on Digits with 128 noise columns, all 192 columns against the top 24, refitted on the full development set. No other fit reads test scores.

## Browser checks

Serve the built site locally with `make serve`. Open the series landing page and check the nine destinations against `parts.yml`. On any part, evaluate [check-page.js](check-page.js) in the browser console and await the result. It visits all 1,315 discrete settings over the nine labs, exercises the worked examples, checks the output and restores the defaults. The returned `settings` counts distinct combinations on that page. Run in both themes at laptop and desktop widths. Inspect the cover and the controls together with the results. The check script is for a development browser and is never loaded by a reader's page.

## Data credit

- Alpaydin and Kaynak, [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI, CC BY 4.0. The plots and thumbnails render the block counts from scikit-learn's copy of the UCI test set.
- Aeberhard and Forina, [Wine](https://doi.org/10.24432/C5PC7J), UCI, CC BY 4.0. The similarity matrices use training rows.
- Fisher, [Iris](https://archive.ics.uci.edu/dataset/53/iris), UCI, CC BY 4.0. The spectrum uses scikit-learn's corrected data.

The UCI material is used under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/).
