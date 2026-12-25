# Data for "Does Going Bayesian Pay?"

`src/fetch_data.py` downloads both files from the UCI Machine Learning Repository, checks
their sha256, and writes them here as CSV with column names. The rows are as published.
`src/bayespay/data.py` drops the exact duplicates and does the grouping described below.
The other two data sets, diabetes and breast cancer, ship with scikit-learn.

| File | Rows | Source | Licence |
|---|---|---|---|
| `concrete.csv` | 1,030 | [Concrete Compressive Strength](https://doi.org/10.24432/C5PK67), given by I-Cheng Yeh | CC BY 4.0 |
| `biodegradation.csv` | 1,055 | [QSAR Biodegradation](https://doi.org/10.24432/C5H60M), given by the Milano Chemometrics and QSAR Research Group | CC BY 4.0 |

## Concrete

- One row is one lab test: seven ingredients in kg per cubic metre of mix, the age in
  days, and the compressive strength in MPa.
- 25 rows are exact duplicates, which leaves 1,005.
- There are 428 distinct mixes. 182 of them were tested at more than one age, up to
  eight, so a mix stays on one side of every split.
- Paper: Yeh (1998), *Cement and Concrete Research* 28(12), 1797–1808.

## Biodegradation

- One row is one chemical: 41 molecular descriptors (`x01` to `x41`, in the order of the
  source file) and a label, `RB` for readily biodegradable or `NRB` for not.
- 3 rows are exact duplicates, which leaves 1,052: 698 `NRB` and 354 `RB`.
- Paper: Mansouri et al. (2013), *Journal of Chemical Information and Modeling* 53(4),
  867–878.
