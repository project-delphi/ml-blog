# Data provenance

The render never downloads. These files are committed; `python/prepare_data.py`
recreates them from the sources named here.

| File | Source | Rows | What the series uses it for |
|---|---|---|---|
| `penguins.csv` | Palmer Penguins, `allisonhorst/palmerpenguins` (Gorman, Williams & Fraser 2014) | 344 | nominal species/island/sex, ratio measurements, multiclass targets |
| `heart.csv` | UCI Heart Disease, Cleveland `processed.cleveland.data` (Detrano et al. 1989) | 297 complete | mixed nominal/ordinal/ratio predictors, binary disease target |
| `ames.csv` | OpenML `house_prices` (data id 42165, De Cock 2011) | 1,460 | high-cardinality `Neighborhood` and `Exterior1st`, skewed `SalePrice` |
| `adult.csv.gz` | UCI Adult / Census Income (Kohavi 1996), stratified 12,000-row sample | 12,000 | 41-level `native_country`, 15-level `occupation`, binary income |
| `california.csv` | California Housing, scikit-learn `fetch_california_housing` (Pace & Barry 1997) | 3,000 | median income, coordinates, house value, spline and prototype examples |
| `wine.csv` | UCI Wine Quality, red (Cortez et al. 2009) | 1,599 | six-level ordered `quality` target |
| `yeast.csv.gz` | OpenML `yeast` (data id 40597; Mulan multilabel benchmark, 40 highest-variance attributes) | 2,417 | 14 binary labels, multilabel target encoding |

`california.csv` is a 3,000-row sample (seed 0) of scikit-learn's
`fetch_california_housing`, the 1990 California census block-group data
(Pace & Barry 1997). The sample keeps the committed file small and gives the R
chunks the same rows as the Python chunks.

Notes:

- `heart.csv` drops the six rows with a missing `ca` or `thal`; scikit-learn and
  R see the same 297 rows.
- The Adult sample is stratified by income and shuffled with seed 0.
- The Ames frame keeps the columns the posts model; the full OpenML table is 80
  columns.
- The yeast frame keeps 40 of 103 attributes, chosen by variance, to keep the
  committed file under 400 kB.
